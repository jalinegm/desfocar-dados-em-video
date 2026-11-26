# desfocar-dados-em-video

Skill (formato `SKILL.md`) que oculta dados pessoais em gravações de tela e tutoriais, localmente. Funciona no **Claude Code**, **Codex** e **OpenCode**.

Gera `<nome>-desfocado.<ext>` ao lado do original, desfocando só as regiões pedidas. Preserva resolução, quadros e timestamps, e copia o áudio sem recodificar.

Exemplos de pedido: "borra os CPFs desse vídeo", "desfoca os nomes e e-mails dos alunos", "oculta os dados pessoais antes de eu publicar".

## Requisitos

`ffmpeg` e `ffprobe` no PATH, Python 3.9+. OCR local (ex.: `tesseract`) é opcional.

## Instalação

```bash
./install.sh            # todos
./install.sh codex      # ou claude | opencode
```

Windows: `.\install.ps1 [claude|codex|opencode|all]`

| Agente      | Pasta de destino                  |
|-------------|-----------------------------------|
| Claude Code | `~/.claude/skills/`               |
| Codex       | `~/.codex/skills/`                |
| OpenCode    | `~/.config/opencode/skills/`      |

Para uso só em um projeto, copie `skills/desfocar-dados-em-video` para `.claude/skills/`, `.codex/skills/` ou `.opencode/skills/` do projeto. Em agentes sem suporte a skills, o `AGENTS.md` aponta para o `SKILL.md`.

## Scripts

- `scripts/desfocar.py ENTRADA regioes.json`: desfoque regional (fixo ou com caminho móvel).
- `scripts/verificar.py ORIGINAL DESFOCADO`: decodificação, resolução, quadros, PTS e hash do áudio.

Revise sempre o resultado quadro a quadro antes de publicar.

## Licença

MIT
