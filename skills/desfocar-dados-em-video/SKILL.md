---
name: desfocar-dados-em-video
description: Oculta dados pessoais e identificadores visíveis em gravações de tela e tutoriais, desfocando só as regiões necessárias e entregando uma cópia local com sufixo "-desfocado", sem alterar o original, o áudio ou o enquadramento. Use sempre que pedirem "borra os CPFs desse vídeo", "desfoca os nomes e e-mails dos alunos", "oculta os dados pessoais antes de eu publicar", "tapa o nome da escola/empresa", "anonimiza essa gravação" ou qualquer variação de borrar, censurar, esconder ou anonimizar informações em vídeo, mesmo que a pessoa não diga "desfocar".
---

# Desfocar dados em vídeo

Entrega uma cópia do vídeo com os dados pedidos ilegíveis. O resto do vídeo fica idêntico: layout, enquadramento, resolução, sequência e timestamps dos quadros, e a faixa de áudio. Nenhum elemento visual ou sonoro novo entra (sem tarja, texto, marca d'água, bipe).

Tudo é local. Não envie quadros ou vídeo a serviços externos: o conteúdo é justamente o que precisa ficar privado.

## Regras da entrega

- Gere `<nome>-desfocado.<ext>` na mesma pasta do original. Preserve o original; nunca sobrescreva.
- Desfoque só as regiões com os dados pedidos. Fora delas, os pixels não mudam.
- Mantenha resolução, taxa de quadros (inclusive variável) e timestamps de apresentação (PTS).
- Copie o áudio sem recodificar (`-c:a copy`) quando o contêiner permitir.
- Coordenadas, posições e intervalos valem só para o vídeo em questão. Nunca reaproveite de outro vídeo.

## O que cobrir

Por padrão, quando o pedido for genérico ("dados pessoais"):

- CPF (e RG, matrícula, telefone, se aparecerem)
- nomes de pessoas
- e-mails pessoais
- datas de nascimento
- **nomes de escolas e de empresas** (pedido do usuário; vale também para logotipos com o nome)

Preserve, salvo pedido contrário: cabeçalhos e controles de tabelas, menus, botões, títulos e contatos institucionais genéricos (ex.: `secretaria@`, `contato@`). Se o pedido citar só alguns tipos ("só os CPFs"), cubra só esses.

## Etapas

### 1. Inspecione o vídeo do início ao fim

- `ffprobe` para resolução, fps, duração, codecs, se a taxa é variável.
- Gere miniaturas (ex.: 1 quadro a cada 2–5 s, grade com `tile`) para mapear as telas.
- Extraia quadros em resolução original dos momentos relevantes para localizar os dados com precisão.
- Examine com mais atenção carregamentos, rolagens, menus, janelas e animações de entrada e saída: dados podem aparecer por poucos quadros. Nesses trechos, extraia quadro a quadro (`-vf select`) ou use passo curto (0,1 s ou menos).
- Guarde capturas e arquivos auxiliares numa pasta temporária local (ex.: `<pasta>/.tmp-desfoque/`).

### 2. Identifique as regiões

- Mapeie cada dado pedido para um retângulo `x,y,w,h` e um intervalo `t0–t1` (segundos), com folga de poucos pixels e ~2 quadros antes e depois.
- Use OCR local como apoio, se existir (ex.: `tesseract` ou `easyocr`; verifique com `which`). Ele ajuda a achar texto e a conferir depois, mas a decisão é da inspeção visual.
- Em tabelas, cubra só as células de dados e preserve cabeçalhos e controles.

### 3. Aplique o desfoque regional

Use `scripts/desfocar.py` (caminho relativo a esta pasta da skill; resolva-o a partir de onde o SKILL.md foi carregado), que lê um JSON de regiões e roda FFmpeg com `crop` + `boxblur` + `overlay` limitados a cada região e intervalo:

```json
{"regioes": [
  {"nome": "cpf tabela", "t0": 12.0, "t1": 31.5,
   "x": 640, "y": 220, "w": 180, "h": 24},
  {"nome": "nome rolando", "t0": 31.5, "t1": 34.0, "w": 260, "h": 22,
   "caminho": [[31.5, 120, 400], [34.0, 120, 180]]}
]}
```

- `caminho` = pontos `[t, x, y]` com interpolação linear, para dados que se movem por rolagem ou animação. Para movimento não linear (easing), use mais pontos ou várias regiões curtas.
- Em janelas sobrepostas, cubra só o dado do fundo ainda visível e deixe os controles da janela de fora (divida em retângulos).
- A força padrão é o raio máximo do `boxblur` para a região. Confirme em resolução original que os caracteres ficaram ilegíveis; se não, aumente o `passes` ou a região.
- Se usar HyperFrames e o efeito disponível atuar no quadro inteiro, não use: aplique o desfoque regional com FFmpeg ou PyAV.

### 4. Exporte

O script já exporta com a mesma resolução, `-fps_mode passthrough` (mantém os PTS, inclusive em VFR), vídeo H.264 de alta qualidade (`crf 14`), `-c:a copy` e `-map_metadata 0`. Se o contêiner não aceitar a cópia do áudio, diga isso na resposta e use o codec mais próximo. Só apague a pasta temporária depois da etapa 5.

### 5. Revise o arquivo exportado

Rode `scripts/verificar.py ORIGINAL DESFOCADO` e depois inspecione a imagem:

- decodificação completa sem erro;
- resolução, número de quadros e PTS iguais ao original;
- hash do áudio igual (`-map 0:a -c copy -f md5`);
- inspecione quadros do vídeo exportado nos limites de cada trecho (um pouco antes de `t0`, em `t0`, em `t1` e um pouco depois), nas rolagens e nas transições, em resolução original, quadro a quadro. Procure quadros em que o dado aparece sem cobertura, ou a região desalinhada;
- confirme que os dados ficaram ilegíveis (OCR no resultado ajuda: não deve reconhecer os dados);
- corrija qualquer vazamento e repita a revisão. Só entregue sem vazamentos.

Quando tudo passar, apague a pasta temporária.

## Resposta final

Informe: o link (caminho) do vídeo `-desfocado`, os tipos de dados cobertos, e qualquer limitação verificada (ex.: dado que aparece em 1 quadro e foi coberto com folga; áudio com dado falado, que esta skill não altera; vídeo com legenda embutida). Se o áudio ou a legenda mencionar dados pessoais, avise: a skill só edita a imagem.
