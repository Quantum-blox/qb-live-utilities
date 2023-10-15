class Target:
    def __init__(self, type, value):
        self.type = type
        self.value = float(value)

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value
        }


class StopLoss:
    def __init__(self, type, value):
        self.type = type
        self.value = float(value)

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value
        }


class Trail:
    def __init__(self, type, if_value, to_value):
        self.type = type
        self.if_value = float(if_value)
        self.to_value = float(to_value)

    def to_dict(self):
        return {
            "type": self.type,
            "if_value": self.if_value,
            "to_value": self.to_value
        }


class WaitAndTrade:
    def __init__(self, type, value):
        self.type = type
        self.value = float(value)

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value
        }


class MultipleEntry:
    def __init__(self, type, value) -> None:
        self.type = type
        self.value = int(value)

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value
        }
