import hashlib


def store(password, filename):
    # ruleid: dvg-weak-password-hash
    a = hashlib.md5(password.encode()).hexdigest()
    # ruleid: dvg-weak-password-hash
    b = hashlib.sha256(password.encode()).hexdigest()
    # ok: dvg-weak-password-hash
    c = hashlib.sha256(filename.encode()).hexdigest()
    return a, b, c
