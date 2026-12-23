"""Local Jupyter kernel that executes code on a running Kaggle Jupyter server.

The server URL is read from the X clipboard at startup and is never written to
disk. Only a remote kernel created by this process is stopped on shutdown.
"""
import json
import subprocess
import uuid
from urllib.parse import urlsplit, urlunsplit

import requests
import websocket
from ipykernel.kernelapp import IPKernelApp
from ipykernel.kernelbase import Kernel


def server_url():
    value = subprocess.check_output(['xclip', '-selection', 'clipboard', '-o'], text=True, timeout=5).strip()
    parts = urlsplit(value)
    if parts.scheme != 'https' or not parts.hostname or not parts.hostname.endswith('.kaggle.net'):
        raise ValueError('Copy the VSCode Compatible URL from Kaggle before starting this kernel.')
    return parts


def endpoint(parts, path, websocket_url=False):
    return urlunsplit(('wss' if websocket_url else parts.scheme, parts.netloc,
                       parts.path.rstrip('/') + path, parts.query, ''))


class KaggleKernel(Kernel):
    implementation = 'kaggle-proxy'
    implementation_version = '0.1'
    language = 'python'
    language_version = '3'
    language_info = {'name': 'python', 'mimetype': 'text/x-python', 'file_extension': '.py'}
    banner = 'Kaggle GPU remote kernel'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._server = server_url()
        self._kernel_id = None
        self._socket = None

    def _connect(self):
        if self._socket:
            return
        response = requests.post(endpoint(self._server, '/api/kernels'), json={'name': 'python3'}, timeout=20)
        if response.status_code not in (200, 201):
            raise RuntimeError(f'Kaggle could not start a kernel (HTTP {response.status_code}).')
        self._kernel_id = response.json()['id']
        self._socket = websocket.create_connection(endpoint(self._server, f'/api/kernels/{self._kernel_id}/channels', True), timeout=10)

    def do_execute(self, code, silent, store_history=True, user_expressions=None, allow_stdin=False, *, cell_meta=None, cell_id=None):
        try:
            self._connect()
            message_id = uuid.uuid4().hex
            message = {'header': {'msg_id': message_id, 'username': 'nvim', 'session': uuid.uuid4().hex,
                                  'msg_type': 'execute_request', 'version': '5.3'},
                       'parent_header': {}, 'metadata': {}, 'channel': 'shell',
                       'content': {'code': code, 'silent': silent, 'store_history': store_history,
                                   'user_expressions': user_expressions or {}, 'allow_stdin': False,
                                   'stop_on_error': True}}
            self._socket.send(json.dumps(message))
            reply, idle = None, False
            while not (reply is not None and idle):
                try:
                    payload = self._socket.recv()
                except websocket.WebSocketTimeoutException:
                    continue
                if not payload:
                    raise RuntimeError('Kaggle closed the kernel connection.')
                if isinstance(payload, bytes):
                    raise RuntimeError('Kaggle sent an unsupported binary Jupyter message.')
                msg = json.loads(payload)
                if msg.get('parent_header', {}).get('msg_id') != message_id:
                    continue
                kind = msg.get('msg_type') or msg.get('header', {}).get('msg_type')
                content = msg.get('content', {})
                if kind == 'execute_reply':
                    reply = content
                elif kind == 'status' and content.get('execution_state') == 'idle':
                    idle = True
                elif kind in ('stream', 'display_data', 'update_display_data', 'execute_result', 'error', 'clear_output'):
                    self.send_response(self.iopub_socket, kind, content)
            return reply
        except KeyboardInterrupt:
            if self._kernel_id:
                try:
                    requests.post(endpoint(self._server, f'/api/kernels/{self._kernel_id}/interrupt'), timeout=5)
                except Exception:
                    pass
            return {'status': 'abort', 'execution_count': self.execution_count}
        except Exception as exc:
            # Don't echo exception strings: HTTP exceptions can contain the secret URL.
            description = f'Kaggle connection failed ({type(exc).__name__}). Check the session and copy its URL again.'
            self.send_response(self.iopub_socket, 'error', {'ename': type(exc).__name__, 'evalue': description, 'traceback': [description]})
            return {'status': 'error', 'execution_count': self.execution_count, 'ename': type(exc).__name__, 'evalue': description, 'traceback': [description]}

    def do_shutdown(self, restart):
        if self._socket:
            self._socket.close()
        if self._kernel_id:
            try:
                requests.delete(endpoint(self._server, f'/api/kernels/{self._kernel_id}'), timeout=5)
            except Exception:
                pass
        return {'status': 'ok', 'restart': restart}


if __name__ == '__main__':
    IPKernelApp.launch_instance(kernel_class=KaggleKernel)
