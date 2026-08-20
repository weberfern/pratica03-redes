import cv2
import socket
import json

SERVER_IP = "127.0.0.1"
SERVER_PORT_VIDEO = 9000
SERVER_PORT_JSON = 9001  # O cliente vai escutar o retorno nesta porta

# SOCKET DE ENVIO
sock_envio = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# SCOKET DE RECEBIMENTO COM BIND
sock_recebimento = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock_recebimento.bind(("0.0.0.0", SERVER_PORT_JSON))
sock_recebimento.settimeout(0.01) # Timeout super baixo para não travar o loop de video

cap = cv2.VideoCapture("video.mp4")

# Variavel auxiliar para iniciar a contagem na tela
quantidade_carros = 0

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    # 1. Reduzir a resolução para caber no pacote UDP (ex: 320x240 ou 640x480)
    frame_redimensionado = cv2.resize(frame, (480, 320))

    # 2. Comprimir o frame para formato JPEG
    # encode_param define a qualidade. 80 é um bom equilíbrio entre tamanho e visibilidade para a IA.
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 80]
    result, encimg = cv2.imencode('.jpg', frame_redimensionado, encode_param)

    # 3. Converter para bytes puros
    dados_bytes = encimg.tobytes()

    # Verificação de segurança: O pacote tem menos de 65KB?
    if len(dados_bytes) < 65000:
        # SE TIVER ENVIA PARA NUVEM (IP + PORTA DO SERVIDOR)
        sock_envio.sendto(dados_bytes, (SERVER_IP, SERVER_PORT_VIDEO))
    else:
        print("Quadro grande demais para UDP!")

    # RECEBER O RETORNO DA NUVEM (JSON)
    try:
        msg, _ = sock_recebimento.recvfrom(1024)
        dados_json = json.loads(msg.decode())
        # Atualiza a variavel de carros se chegar pacote novo
        quantidade_carros = dados_json.get("carros", quantidade_carros)
    except socket.timeout:
        pass

    # MOSTRAR O RESULTADO NA TELA
    texto = f"Carros: {quantidade_carros}"
    cv2.putText(frame_redimensionado, texto, (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow("Dashcam - Visao do Motorista", frame_redimensionado)
    if cv2.waitKey(30) & 0xFF == ord('q'): # O 30 simula ~30fps na leitura local
        break

cap.release()
cv2.destroyAllWindows()