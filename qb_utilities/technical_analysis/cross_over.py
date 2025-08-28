class CrossOver:

    @staticmethod
    def bullish_crossover(open, close, limit):
        # open=24900
        # limit=24950
        # close=25000
        return open < limit < close

    # TODO: move it to technical_analysis crossover.py
    @staticmethod
    def bearish_crossover(open, close, limit):
        # open = 25000
        # limit = 24950
        # close = 24900
        return open > limit > close
