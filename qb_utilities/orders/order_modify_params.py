class OrderModifyParams:
    def __init__(self, price=None, trigger_price=None, quantity=None, order_type=None):
        self.newPrice = price
        self.newTriggerPrice = trigger_price  # Applicable in case of SL order
        self.newQty = quantity
        self.newOrderType = order_type  # Ex: Can change LIMIT order to SL order or vice versa. Not supported by all brokers

    def __str__(self):
        return (
            "newPrice="
            + str(self.newPrice)
            + ", newTriggerPrice="
            + str(self.newTriggerPrice)
            + ", newQty="
            + str(self.newQty)
            + ", newOrderType="
            + str(self.newOrderType)
        )
