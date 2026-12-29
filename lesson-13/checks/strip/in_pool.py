from multiprocessing import Pool
from steps import clean, fit, noted, report, tiles

def both(tile):
    return noted(fit, noted(clean, tile))

if __name__ == "__main__":
    with Pool(4) as pool:
        print(report(pool.map(both, tiles(), chunksize=1)))
