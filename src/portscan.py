import socket, queue, time
from threading import Thread, Lock

def scan(ipList, portList, timeout):
    total = []
    q = queue.Queue()
    for ip in ipList:

        if not portList:
            for port in range(1, 1025):
                q.put(port)
        else:
            for port in portList:
                q.put(port)

        results = []
        lock = Lock()
        threads = [Thread(target=worker, args=(ip, q, results, lock), daemon=True) for _ in range(100)]

        for thread in threads:
            thread.start()

        ## Timeout value implemented as larger scans on hosts with no open ports can take a while
        cTime = time.time()
        if timeout:
            while time.time() - cTime < timeout:
                pass
        else:
            for thread in threads:
                thread.join()

        total.append([ip, results])

    return total

def worker(ip, q, results, lock):
    while True:
        try:
            port = q.get_nowait()
        except queue.Empty:
            return
        if pScan(ip, port):
            with lock:
                results.append(port)

def pScan(ip, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    socket.setdefaulttimeout(1)
    try:
        return s.connect_ex((ip, port)) == 0
    finally:
        s.close()


