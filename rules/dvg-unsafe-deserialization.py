import json
import pickle


def load(blob):
    # ruleid: dvg-unsafe-deserialization
    a = pickle.loads(blob)
    # ok: dvg-unsafe-deserialization
    b = json.loads(blob)
    return a, b
