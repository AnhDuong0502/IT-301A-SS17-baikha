def normalize(code):
    return code.strip().upper()


def is_valid_code(code):
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


class SellerRanking:
    def __init__(self):
        self._board = []
        self._ratings = {}

    def _valid_rating(self, rating):
        return isinstance(rating, (int, float)) and not isinstance(rating, bool) and 0 <= rating <= 5

    def _comes_before(self, code_a, rating_a, code_b, rating_b):
        return rating_a > rating_b or (rating_a == rating_b and code_a < code_b)

    def _place_shop(self, code, rating):
        self._board.append([code, rating])
        idx = len(self._board) - 1
        while idx > 0 and self._comes_before(code, rating, self._board[idx - 1][0], self._board[idx - 1][1]):
            self._board[idx] = self._board[idx - 1]
            idx -= 1
        self._board[idx] = [code, rating]

    def _remove_shop(self, code):
        n = len(self._board)
        pos = 0
        while pos < n and self._board[pos][0] != code:
            pos += 1
        while pos < n - 1:
            self._board[pos] = self._board[pos + 1]
            pos += 1
        if pos < n:
            self._board.pop()

    def add(self, code, rating):
        key = normalize(code)
        if not is_valid_code(key):
            return f"Mã không hợp lệ: {key}"
        if not self._valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if key in self._ratings:
            return f"Shop đã có: {key}"
        self._ratings[key] = rating
        self._place_shop(key, rating)
        return f"Đã thêm {key}: {rating} sao"

    def update(self, code, rating):
        if not self._valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        key = normalize(code)
        if key not in self._ratings:
            return f"Không có shop {key}"
        old_rating = self._ratings[key]
        self._ratings[key] = rating
        self._remove_shop(key)
        self._place_shop(key, rating)
        return f"Đã cập nhật {key}: {old_rating} -> {rating} sao"

    def top(self, k):
        if k <= 0:
            return []
        limit = k if k < len(self._board) else len(self._board)
        return [f"{i + 1}. {self._board[i][0]} {self._board[i][1]} sao" for i in range(limit)]

    def rank_of(self, code):
        key = normalize(code)
        if key not in self._ratings:
            return f"Không có shop {key}"
        for i in range(len(self._board)):
            if self._board[i][0] == key:
                return f"{key} đứng thứ {i + 1}/{len(self._board)}"
        return f"Không có shop {key}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
