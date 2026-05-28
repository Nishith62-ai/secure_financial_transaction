from preprocess import load_data, preprocess

def run():
    df = load_data("data/paysim_small.csv")
    X, y = preprocess(df)
    print("Pipeline executed")

if __name__ == "__main__":
    run()