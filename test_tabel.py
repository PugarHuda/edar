"""Tables must be readable from several processes at once. On Linux children share the parent's open file, so nothing may be read from it later."""
import multiprocessing as mp
import model, model_awal, langit

def read(_):
    try:
        for _ in range(8): [z[k] for z in (model.Z, model.Z2, model_awal.Z, langit._G) for k in ('C', 'S')]
    except Exception as e: return repr(e)[:90]

if __name__ == '__main__':
    with mp.get_context('fork' if 'fork' in mp.get_all_start_methods() else 'spawn').Pool(4) as p: bad = [e for e in p.map(read, range(8), 1) if e]
    assert not bad, bad
    print('ok')
