from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, holder_name, balance=0):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")

        self.account_number = account_number
        self.holder_name = holder_name
        self.__balance = float(balance)

    @property
    def balance(self):
        return self.__balance

    def _update_balance(self, value):
        self.__balance = float(value)

    @property
    def holder_name(self):
        return self._holder_name

    @holder_name.setter
    def holder_name(self, value):
        self._holder_name = " ".join(value.strip().upper().split())

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, holder_name, balance=0, interest_rate=0.05):
        super().__init__(account_number, holder_name, balance)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền phải lớn hơn 0.")
        self._update_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền phải lớn hơn 0.")

        penalty = amount * 0.02
        total = amount + penalty

        if total > self.balance:
            print("Số dư không đủ để thực hiện giao dịch và thanh toán phí phạt (2%).")
            return False
        self._update_balance(self.balance - total)
        print(f"Rút tiền thành công! Số tiền rút: {amount:,.0f} VND | Phí phạt 2%: {penalty:,.0f} VND | Số dư còn lại: {self.balance:,.0f} VND")
        return True

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._update_balance(self.balance + interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number, holder_name, balance=0, credit_limit=20_000_000):
        super().__init__(account_number, holder_name, balance)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền phải lớn hơn 0.")
        self._update_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền phải lớn hơn 0.")
        if self.balance - amount < -self.credit_limit:
            print("Lỗi: Vượt quá hạn mức thấu chi cho phép.")
            return False
        self._update_balance(self.balance - amount)
        print(f"Rút tiền thành công! (Sử dụng hạn mức thấu chi) | Số tiền rút: {amount:,.0f} VND | Số dư hiện tại: {self.balance:,.0f} VND")
        return True


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            cashback = amount * 0.01
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
            return cashback
        return 0

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def deposit(self, amount):
        super().deposit(amount)
        cashback = self.cashback_reward(amount)
        self._update_balance(self.balance + cashback)


class BasePaymentGateway:
    gateway_name = "Gateway"

    def execute_pay(self, account, amount):
        print(f"[Hệ thống {self.gateway_name}]: Đang xử lý tài khoản {account.account_number}...")
        limit = -account.credit_limit if isinstance(account, CreditAccount) else 0
        if account.balance - amount < limit:
            print("Thanh toán thất bại do không đủ hạn mức hoặc số dư.")
            return False
        account._update_balance(account.balance - amount)
        print(f"Xác thực thanh toán bằng Duck Typing thành công! Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND. Số dư mới: {account.balance:,.0f} VND.")
        return True

class VNPayGateway(BasePaymentGateway):
    gateway_name = "VNPay"

class ViettelMoneyGateway(BasePaymentGateway):
    gateway_name = "Viettel Money"


def process_payment(payment_gateway, account, amount):
    try:
        return payment_gateway.execute_pay(account, amount)
    except AttributeError:
        print("Lỗi: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")
        return False


def choose_account(accounts):
    if len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản trong hệ thống để thực hiện.")
        return None
    for i, acc in enumerate(accounts):
        print(f"[{i}] {acc.account_number} - {acc.holder_name} ({acc.balance:,.0f} VND)")
    try:
        return accounts[int(input("Chọn tài khoản: "))]
    except (ValueError, IndexError):
        print("Lựa chọn không hợp lệ.")
        return None


def main():
    accounts = []
    current_account = None

    while True:
        match input(
            """
===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====
1. Mở tài khoản mới
2. Xem thông tin & MRO
3. Giao dịch Nạp / Rút tiền
4. Tích lũy lãi suất
5. Gộp tài khoản & So sánh
6. Thanh toán hóa đơn
7. Thoát
==============================================
Chọn chức năng (1-7): """
        ):
            case "1":
                try:
                    account_type = input("1. Savings Account\n2. Credit Account\n3. Hybrid Account\nChọn loại tài khoản (1-3): ")
                    acc_num = input("Nhập số tài khoản 10 chữ số: ")
                    holder = input("Nhập tên chủ tài khoản: ")

                    match account_type:
                        case "1":
                            current_account = SavingsAccount(acc_num, holder, interest_rate=float(input("Nhập lãi suất năm: ")))
                        case "2":
                            current_account = CreditAccount(acc_num, holder, credit_limit=float(input("Nhập hạn mức tín dụng: ")))
                        case "3":
                            current_account = HybridAccount(acc_num, holder, interest_rate=float(input("Nhập lãi suất năm: ")))

                        case _:
                            print("Lựa chọn không hợp lệ.")
                            continue

                    accounts.append(current_account)

                    print(f"\nMở tài khoản thành công!\nChủ tài khoản: {current_account.holder_name}")

                except ValueError as e:
                    print(e)

            case "2":
                if not current_account:
                    print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản trước.")
                    continue
                print(f"\nLoại tài khoản: {type(current_account).__name__} | Ngân hàng: {current_account.bank_name} | Số tài khoản: {current_account.account_number} | Chủ tài khoản: {current_account.holder_name} | Số dư: {current_account.balance:,.0f} VND")

                if hasattr(current_account, "interest_rate"):
                    print(f"Lãi suất: {current_account.interest_rate * 100:.1f}%/năm")
                if hasattr(current_account, "credit_limit"):
                    print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")

                print(
                    "MRO:",
                    [cls.__name__ for cls in type(current_account).__mro__]
                )

            case "3":
                if not current_account:
                    print("Vui lòng mở tài khoản trước.")
                    continue

                try:
                    action = input("1. Nạp tiền\n2. Rút tiền\nChọn giao dịch (1-2): ")
                    amount = float(input("Nhập số tiền: "))

                    match action:
                        case "1":
                            current_account.deposit(amount)
                            print(f"Nạp tiền thành công! Số dư mới: {current_account.balance:,.0f} VND")

                        case "2":
                            current_account.withdraw(amount)

                        case _:
                            print("Lựa chọn không hợp lệ.")

                except ValueError as e:
                    print(e)

            case "4":
                if not isinstance(current_account, (SavingsAccount, HybridAccount)):
                    print("Tài khoản hiện tại không hỗ trợ tính năng tính lãi.")
                    continue
                interest = current_account.apply_interest()
                print(f"\nSố dư mới: {current_account.balance:,.0f} VND | Tiền lãi nhận được: {interest:,.0f} VND")

            case "5":
                if not current_account:
                    print("Vui lòng mở tài khoản trước.")
                    continue

                other = choose_account(accounts)

                if not other or other is current_account:
                    continue

                print(f"\n[Kết quả So sánh (__lt__)]: {'NHỎ HƠN' if current_account < other else 'KHÔNG NHỎ HƠN'}")
                print(f"[Kết quả Tổng hợp (__add__)]: {current_account + other:,.0f} VND")

            case "6":
                if not current_account:
                    print("Vui lòng mở tài khoản trước.")
                    continue

                gateway = input("1. VNPay\n2. Viettel Money\n3. Gateway lỗi\nChọn (1-3): ")

                amount = float(input("Nhập số tiền hóa đơn: "))

                gw = VNPayGateway() if gateway == "1" else ViettelMoneyGateway() if gateway == "2" else object()

                process_payment(gw, current_account, amount)

            case "7":
                print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
                break

            case _:
                print("Chức năng không hợp lệ.")


if __name__ == "__main__":
    main()