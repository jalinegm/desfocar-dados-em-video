#!/usr/bin/env python3
"""Desfoque regional com FFmpeg.

Uso: python desfocar.py ENTRADA.mp4 regioes.json [--saida SAIDA] [--crf 14] [--passes 3] [--dry-run]

regioes.json: {"regioes": [{"nome", "t0", "t1", "w", "h", "x", "y"}  # fixa
                             ou {..., "caminho": [[t, x, y], ...]}]}  # móvel
Só as regiões/intervalos listados mudam. Resolução, PTS e áudio são preservados.
"""
import argparse, json, subprocess, sys
from pathlib import Path


def ffprobe(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "json", str(path)])
    s = json.loads(out)["streams"][0]
    return s["width"], s["height"]


def expr_caminho(pontos, eixo):
    """Expressão ffmpeg com interpolação linear por partes de x (eixo=1) ou y (eixo=2)."""
    p = sorted(pontos)
    e = f"{p[-1][eixo]}"
    for (ta, *a), (tb, *b) in reversed(list(zip(p, p[1:]))):
        va, vb = a[eixo - 1], b[eixo - 1]
        seg = f"({va}+({vb}-{va})*(t-{ta})/({tb}-{ta}))"
        e = f"if(lt(t,{tb}),{seg},{e})"
    return f"if(lt(t,{p[0][0]}),{p[0][eixo]},{e})"


def montar_filtro(regioes, W, H, passes):
    partes, atual = [], "[0:v]"
    for i, r in enumerate(regioes):
        w, h = int(r["w"]), int(r["h"])
        w, h = min(w, W) // 2 * 2, min(h, H) // 2 * 2
        if "caminho" in r:
            ex, ey = expr_caminho(r["caminho"], 1), expr_caminho(r["caminho"], 2)
        else:
            ex, ey = str(int(r["x"])), str(int(r["y"]))
        # mantém o retângulo dentro do quadro
        ex = f"min(max({ex},0),{W - w})"
        ey = f"min(max({ey},0),{H - h})"
        raio = max(1, min(w, h) // 2 - 1)
        rc = max(1, min(w, h) // 4 - 1)  # croma tem metade da resolução
        en = f"between(t,{r['t0']},{r['t1']})"
        nxt = f"[v{i}]"
        partes.append(
            f"{atual}split[a{i}][b{i}];"
            f"[b{i}]crop={w}:{h}:x='{ex}':y='{ey}',boxblur={raio}:{passes}:{rc}:{passes}[c{i}];"
            f"[a{i}][c{i}]overlay=x='{ex}':y='{ey}':enable='{en}'{nxt}"
        )
        atual = nxt
    return ";".join(partes), atual


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("regioes")
    ap.add_argument("--saida")
    ap.add_argument("--crf", default="14")
    ap.add_argument("--passes", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    ent = Path(a.entrada)
    saida = Path(a.saida) if a.saida else ent.with_name(f"{ent.stem}-desfocado{ent.suffix}")
    if saida.resolve() == ent.resolve():
        sys.exit("A saída não pode ser o original.")
    regioes = json.loads(Path(a.regioes).read_text(encoding="utf-8"))["regioes"]
    if not regioes:
        sys.exit("Nenhuma região informada.")
    W, H = ffprobe(ent)
    filtro, rotulo = montar_filtro(regioes, W, H, a.passes)
    cmd = ["ffmpeg", "-y", "-i", str(ent), "-filter_complex", filtro,
           "-map", rotulo, "-map", "0:a?", "-map_metadata", "0",
           "-fps_mode", "passthrough", "-c:v", "libx264", "-crf", a.crf,
           "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "copy", str(saida)]
    if a.dry_run:
        print(" ".join(f'"{c}"' if " " in c or ";" in c else c for c in cmd))
        return
    subprocess.check_call(cmd)
    print(f"Saída: {saida}")


if __name__ == "__main__":
    main()
