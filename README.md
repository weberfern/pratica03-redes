# 🚀 Prática 03 - Offloading de Processamento de Vídeo com Machine Learning

Projeto em Python para captura de vídeo via dashcam, envio de frames ao servidor (local ou na nuvem) e detecção de objetos usando o modelo `yolo11n.pt`. O foco é monitoramento de tráfego e segurança através de um Thin Client.

## 📘 Visão geral

- **Por que fazer Offloading?**

Existem alguns outros exemplos, mas um exemplo que me ocorre é o de "Dashcam" (câmera de painel de carro) ou um óculos de Realidade Aumentada. Esses dispositivos têm restrições severas de bateria, aquecimento e poder de processamento. Se tentarmos rodar um modelo avançado como o YOLOv8 nativamente neles a 30 FPS (Quadros Por Segundo), a bateria acabará em minutos e o dispositivo superaquecerá.
A solução moderna para isso é o Computation Offloading. O dispositivo "pobre" em recursos atua apenas como um capturador (Thin Client). Ele transmite o vídeo bruto para um Servidor de Borda (Edge Server) ou Nuvem (Cloud), que possui GPUs potentes. O servidor roda a Inteligência Artificial e devolve apenas o resultado (metadados), economizando recursos e banda.

O sistema é composto por duas partes principais:

- **dashcam cliente**: captura frames da câmera (ou arquivo) e transmite para o servidor.
- **servidor (nuvem/local)**: recebe frames ou pacotes compactados, executa inferência com `yolo11n.pt`, registra eventos e dispara alertas quando necessário.

## ⚙️ Funcionalidades

- Captura contínua de vídeo pela dashcam.
- Transmissão de frames ou pacotes comprimidos ao servidor.
- Detecção de objetos (veículos, pedestres, sinais) usando `yolo11n.pt`.
- Envio apenas de metadados/detecções para reduzir consumo de banda.
- Estrutura para alertas (e-mail/HTTP) quando eventos críticos ocorrem.
- Armazenamento de logs de detecção e imagens selecionadas.

## 📂 Estrutura do projeto

- `dashcam_cliente.py`: captura de vídeo e envio ao servidor.
- `nuvem_servidor.py`: recepção, inferência com o modelo e armazenamento/resposta.
- `yolo11n.pt`: modelo de detecção (não versionar se for grande).
- `video.mp4`: vídeo de apresentação para leitura do servidor.

## ✅ Requisitos

- Python 3.10+.
- `yolo11n.pt` presente no diretório do servidor (ou caminho configurado).
- Rede entre cliente e servidor (mesma rede local ou endereço público configurado).
- GPU opcional para acelerar inferência.

## 🛠️ Instalação

1. Crie e ative um ambiente virtual (opcional):

```bash
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
.venv\Scripts\activate    # Windows PowerShell
```

2. Instale as dependências:

```bash
pip install opencv-python ultralytics torch
```

## ▶️ Execução

1. Inicie o servidor:

```bash
python nuvem_servidor.py
```

2. Em outro terminal, inicie o cliente dashcam:

```bash
python dashcam_cliente.py
```

## Questões para Análise e Melhorias

- **1. O UDP não garante entrega nem ordem. O que acontece com o seu vídeo se alguns pacotes UDP da imagem se perderem no meio do caminho? O código atual "crasha" ou apenas "pula" um quadro?**
  
	O código não entra em falha crítica (*crasha*); ele apenas "pula" a iteração afetada. A arquitetura implementa o conceito de Degradação Graciosa (*Graceful Degradation*). No servidor, se o pacote chegar incompleto, a decodificação da matriz falhará silenciosamente e retornará um valor nulo, e a verificação explícita impede que a IA processe um dado vazio. No cliente, a leitura do JSON ocorre dentro de um bloco com tempo limite (*timeout*). Caso o pacote de resposta se perca, o erro de *timeout* é ignorado e o vídeo continua rodando localmente com a última contagem armazenada, sem interrupções visuais para o usuário.

- **2. Por que foi estritamente necessário usar o cv2.imencode('.jpg') antes de enviar, em vez de enviar o frame (que é um numpy array) diretamente? Qual o impacto disso na qualidade da IA?**

	A compressão foi obrigatória por causa das restrições lógicas do protocolo UDP e da MTU da rede. O campo de comprimento do cabeçalho UDP limita a carga útil a menos de 65.535 bytes. Como uma matriz bruta sem compressão ultrapassa a marca de múltiplos megabytes, o envio direto causaria a rejeição imediata pelo sistema com o erro `OSError: [Errno 90] Message too long`. O uso do JPEG resolve esse gargalo através da compressão com perdas. O impacto na IA é mínimo, pois o YOLO identifica objetos por meio de geometrias, contrastes e bordas, características preservadas na etapa de quantização do JPEG.

- **3. Se o Servidor de IA demorar 200ms para processar um quadro, o que acontecerá com a fila do Socket no Cliente? Como você resolveria o acúmulo de pacotes velhos?**

	A diferença entre a rápida geração de quadros pelo cliente (~33ms) e o tempo mais lento de inferência do servidor (200ms) causará o *Buffer Bloat* (Acúmulo de Fila). Os datagramas UDP enviados ficarão retidos no *buffer* de recepção do sistema operacional do servidor, resultando em um atraso progressivo e acumulativo entre a filmagem real e a exibição da detecção na tela. A resolução técnica para esse acúmulo exige a aplicação de *Frame Dropping*: o servidor deve realizar sucessivas leituras não-bloqueantes (`recvfrom`) em *loop* para descartar propositalmente os pacotes velhos da fila, fornecendo à rede neural apenas a imagem mais recente recebida no momento da inferência.

## 👥 Integrantes

| Nome completo | Matrícula |
| --- | --- |
| Everlir Richardson da Silva | 2023009842 |
| Genildo da Silva Ferreira | 2025013782 |
| Jefferson da Rocha Teodoro | 2025014000 |
| Jefferson Rodrigues de Oliveira | 2025013432 |
| José Valbério da Silva Sousa | 2023009691 |
| Maria Fernanda Sousa Silva | 2025019580 |
| Weber Fernandes da Silva | 2025019356 |
| Yan Brasil Angelim de Brito | 2025019024 |

## 📦 Dependências principais

- `opencv-python` (fornece `cv2`)
- `numpy`
- `ultralytics` (fornece a API `YOLO` usada no servidor)

---