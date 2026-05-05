import socket
import threading
import paramiko
import time
import json
import base64
import ssl

class BaseTunnel:
    def __init__(self, payload, local_port=8080):
        self.payload = payload
        self.local_port = local_port
        self.running = False
        self.logger = print

    def log(self, message):
        self.logger(f"[{time.strftime('%H:%M:%S')}] {message}")

    def format_payload(self, host):
        p = self.payload.replace("[host]", host)
        p = p.replace("[crlf]", "\r\n")
        p = p.replace("[lf]", "\n")
        p = p.replace("[cr]", "\r")
        p = p.replace("[protocol]", "HTTP/1.1")
        p = p.replace("[ua]", "Mozilla/5.0")
        return p.encode()

    def start_server(self, handle_func):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('127.0.0.1', self.local_port))
        self.server_socket.listen(5)
        self.running = True
        self.log(f"Tunnel running on 127.0.0.1:{self.local_port}")
        while self.running:
            try:
                client_sock, addr = self.server_socket.accept()
                threading.Thread(target=handle_func, args=(client_sock,), daemon=True).start()
            except: break

    def stop(self):
        self.running = False
        if hasattr(self, 'server_socket'):
            self.server_socket.close()

class SSHTunnel(BaseTunnel):
    def __init__(self, host, port, user, pwd, payload, local_port=8080):
        super().__init__(payload, local_port)
        self.ssh_host = host
        self.ssh_port = int(port)
        self.ssh_user = user
        self.ssh_pass = pwd

    def start(self):
        try:
            self.log(f"Connecting SSH: {self.ssh_host}...")
            self.ssh_client = paramiko.SSHClient()
            self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.ssh_client.connect(self.ssh_host, self.ssh_port, self.ssh_user, self.ssh_pass, timeout=10)
            self.log("SSH Connected!")
            self.start_server(self.handle_ssh)
        except Exception as e:
            self.log(f"SSH Error: {e}")
            self.stop()

    def handle_ssh(self, client_sock):
        try:
            data = client_sock.recv(4096)
            if not data: return
            # Simplified target extraction
            target_host, target_port = "hutch.lk", 80 # Default
            transport = self.ssh_client.get_transport()
            channel = transport.open_channel("direct-tcpip", (target_host, target_port), client_sock.getpeername())
            if channel:
                channel.send(self.format_payload(target_host))
                self.bridge(client_sock, channel)
        except: pass

    def bridge(self, s1, s2):
        def f(src, dst):
            try:
                while self.running:
                    d = src.recv(4096)
                    if not d: break
                    dst.send(d)
            except: pass
            finally: src.close(); dst.close()
        threading.Thread(target=f, args=(s1, s2), daemon=True).start()
        threading.Thread(target=f, args=(s2, s1), daemon=True).start()

class SSLTunnel(BaseTunnel):
    def __init__(self, sni, port, payload, local_port=8080):
        super().__init__(payload, local_port)
        self.sni = sni
        self.port = int(port)

    def start(self):
        self.log(f"Starting SSL/TLS Tunnel with SNI: {self.sni}...")
        self.start_server(self.handle_ssl)

    def handle_ssl(self, client_sock):
        try:
            context = ssl.create_default_context()
            with socket.create_connection((self.sni, self.port)) as sock:
                with context.wrap_socket(sock, server_hostname=self.sni) as ssock:
                    ssock.send(self.format_payload(self.sni))
                    self.bridge(client_sock, ssock)
        except Exception as e:
            self.log(f"SSL Error: {e}")

    def bridge(self, s1, s2):
        # Same bridge logic
        def f(src, dst):
            try:
                while self.running:
                    d = src.recv(4096)
                    if not d: break
                    dst.send(d)
            except: pass
        threading.Thread(target=f, args=(s1, s2), daemon=True).start()
        threading.Thread(target=f, args=(s2, s1), daemon=True).start()

class ShadowsocksTunnel(BaseTunnel):
    def start(self):
        self.log("Shadowsocks protocol selected (Structure ready).")
        self.log("Note: Requires shadowsocks core for full implementation.")

class V2RayTunnel(BaseTunnel):
    def start(self):
        self.log("V2Ray protocol selected (Structure ready).")
        self.log("Note: Requires v2ray-core binary for full implementation.")

def parse_ehi(file_path):
    # Same as before
    try:
        with open(file_path, 'rb') as f:
            data = f.read()
        decoded = data.decode('utf-8', errors='ignore')
        if '{' in decoded:
            return json.loads(decoded[decoded.find('{'):decoded.rfind('}')+1])
    except: pass
    return {"error": "Locked"}
