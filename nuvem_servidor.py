import socket
import cv2
import numpy as np
import json
from ultralytics import YOLO

# Inicializa o modelo
model = YOLO('yolo11n.pt')
vehicle_classes = [2, 3, 5, 7]

# Configurar o socket UDP para escutar na porta 9000
sock_servidor = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# sock_servidor.bind()
sock_servidor.bind(("0.0.0.0", 9000))

print("[*] Servidor Cloud de IA aguardando streams de video...")

while True:
    # Recebe os bytes do JPEG. Usamos um buffer grande (65535)
    dados_bytes, endereco_cliente = sock_servidor.recvfrom(65535)

    # 1. Transformar os bytes recebidos de volta em um array do NumPy
    np_arr = np.frombuffer(dados_bytes, dtype=np.uint8)

    # 2. Decodificar o JPEG para uma matriz de imagem do OpenCV
    frame_recebido = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if frame_recebido is not None:
        # 3. Roda a IA!
        results = model.predict(frame_recebido, conf=0.5, classes=vehicle_classes, verbose=False)

        # EXTRAI A CONTAGEM E ARMAZENA NA VARIÁVEL
        contagem = len(results[0].boxes)

        # LOG NO SERVIDOR DA CONTAGEM
        print(f"Log: Quadro recebido! IA detectou {contagem} carro(s).")

        # MONTAR E ENVIAR O FEEDBACK
        resposta = {"carros": contagem}

        # Conversão para JSON em bytes
        msg_bytes = json.dumps(resposta).encode()
        
        # Envio forçando a porta 9001
        dest = (endereco_cliente[0], 9001)
        sock_servidor.sendto(msg_bytes, dest)