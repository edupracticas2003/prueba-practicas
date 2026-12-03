python3 -c "
import socket, threading
def pipe(src, dst):
    try:
        while True:
            data = src.recv(4096)
            if not data: break
            dst.sendall(data)
    except: pass
    finally: src.close(); dst.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('0.0.0.0', 3308))
server.listen(5)
print('🚀 Puente ZeroTier activo en tu Mac para tw_com_labels en DEMO (Puerto 3308 => 4586). No cierres esta terminal...')

while True:
    src, addr = server.accept()
    dst = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        dst.connect(('172.23.87.142', 3406))
        threading.Thread(target=pipe, args=(src, dst)).start()
        threading.Thread(target=pipe, args=(dst, src)).start()
    except Exception as e:
        print('Error conectando a MySQL:', e)
        src.close()
"

