#!/usr/bin/env python3
"""Verifica a cópia desfocada contra o original.

Uso: python verificar.py ORIGINAL DESFOCADO
Confere: decodificação completa, resolução, quantidade e PTS dos quadros, hash do áudio.
Retorna código 1 se algo falhar. A inspeção visual dos trechos desfocados continua necessária.
"""
import json, subprocess, sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def pts(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "frame=pts_time,best_effort_timestamp_time", "-of", "json", path])
    return [f.get("pts_time") or f.get("best_effort_timestamp_time")
            for f in json.loads(r.stdout)["frames"]]


def dims(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height", "-of", "json", path])
    s = json.loads(r.stdout)["streams"][0]
    return s["width"], s["height"]


def audio_md5(path):
    r = run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-c", "copy", "-f", "md5", "-"])
    return r.stdout.strip() if r.returncode == 0 else None


def main(orig, out):
    ok = True

    def check(nome, cond, detalhe=""):
        nonlocal ok
        print(f"[{'OK' if cond else 'FALHA'}] {nome} {detalhe}")
        ok &= bool(cond)

    r = run(["ffmpeg", "-v", "error", "-i", out, "-f", "null", "-"])
    check("decodifica até o fim", r.returncode == 0 and not r.stderr.strip(), r.stderr.strip()[:200])
    check("resolução igual", dims(orig) == dims(out), f"{dims(orig)} vs {dims(out)}")
    a, b = pts(orig), pts(out)
    check("mesma quantidade de quadros", len(a) == len(b), f"{len(a)} vs {len(b)}")
    check("mesmos PTS", a == b)
    ha, hb = audio_md5(orig), audio_md5(out)
    check("hash do áudio igual", ha == hb, f"{ha} vs {hb}" if ha != hb else (ha or "sem áudio"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
