from abc import ABC, abstractmethod


def money(value):
    return f"{value:,.0f}"


def input_money(message):
    while True:
        try:
            value = float(input(message).replace(",", ""))
            if value <= 0:
                print("Số tiền phải lớn hơn 0")
                continue
            return value
        except:
            print("Nhập sai định dạng tiền")


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, balance=0):
        if not BaseAccount.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ")

        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = balance

    @property
    def balance(self):
        # Chỉ cho đọc số dư, không cho sửa trực tiếp
        return self.__balance

    def update_balance(self, new_balance):
        # Hàm này để class con thay đổi số dư
        self.__balance = new_balance

    @property
    def owner_name(self):
        return self.__owner_name

    @owner_name.setter
    def owner_name(self, value):
        value = " ".join(value.split()).upper()

        if value == "":
            raise ValueError("Tên không được để trống")

        self.__owner_name = value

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

    def show_info(self):
        print("Loại tài khoản:", self.__class__.__name__)
        print("Ngân hàng:", self.bank_name)
        print("Số tài khoản:", self.account_number)
        print("Chủ tài khoản:", self.owner_name)
        print("Số dư:", money(self.balance), "VND")


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate):
        super().__init__(account_number, owner_name)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self.update_balance(self.balance + amount)

        print("Nạp tiền thành công")
        print("Số dư mới:", money(self.balance), "VND")

    def withdraw(self, amount):
        fee = amount * 0.02
        total = amount + fee

        if total > self.balance:
            print("Không đủ số dư để rút")
            return

        self.update_balance(self.balance - total)

        print("Rút tiền thành công")
        print("Số tiền rút:", money(amount), "VND")
        print("Phí phạt 2%:", money(fee), "VND")
        print("Số dư còn lại:", money(self.balance), "VND")

    def apply_interest(self):
        old_balance = self.balance
        interest = self.balance * self.interest_rate

        self.update_balance(self.balance + interest)

        print("Số dư trước tính lãi:", money(old_balance), "VND")
        print("Lãi suất:", self.interest_rate * 100, "%")
        print("Tiền lãi:", money(interest), "VND")
        print("Số dư mới:", money(self.balance), "VND")

    def show_info(self):
        super().show_info()
        print("Lãi suất:", self.interest_rate * 100, "% / năm")


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit):
        super().__init__(account_number, owner_name)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self.update_balance(self.balance + amount)

        print("Nạp tiền thành công")
        print("Số dư mới:", money(self.balance), "VND")

    def withdraw(self, amount):
        new_balance = self.balance - amount

        if new_balance < -self.credit_limit:
            print("Vượt quá hạn mức thấu chi cho phép")
            return

        self.update_balance(new_balance)

        print("Rút tiền thành công")
        print("Số tiền rút:", money(amount), "VND")
        print("Số dư hiện tại:", money(self.balance), "VND")

    def show_info(self):
        super().show_info()
        print("Hạn mức tín dụng:", money(self.credit_limit), "VND")


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            cashback = amount * 0.01
            self.update_balance(self.balance + cashback)

            print(
                "Ưu đãi Premium: hoàn tiền",
                money(cashback),
                "VND"
            )


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def deposit(self, amount):
        self.update_balance(self.balance + amount)

        print("Nạp tiền thành công")

        self.cashback_reward(amount)

        print("Số dư mới:", money(self.balance), "VND")


class VNPayGateway:
    def execute_pay(self, account, amount):
        print("[VNPay] Đang kết nối tài khoản", account.account_number)
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print("[Viettel Money] Đang kết nối tài khoản", account.account_number)
        account.withdraw(amount)


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)

        print("Thanh toán thành công")
        print("Số tiền hóa đơn:", money(amount), "VND")
        print("Số dư mới:", money(account.balance), "VND")

    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")


def create_account(accounts):
    print("\n--- MỞ TÀI KHOẢN MỚI ---")
    print("1. Tài khoản tiết kiệm")
    print("2. Tài khoản tín dụng")
    print("3. Tài khoản Hybrid")

    choice = input("Chọn loại tài khoản: ")

    account_number = input("Nhập số tài khoản 10 chữ số: ")

    if not BaseAccount.validate_account_number(account_number):
        print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        return None

    for acc in accounts:
        if acc.account_number == account_number:
            print("Số tài khoản đã tồn tại")
            return None

    owner_name = input("Nhập tên chủ tài khoản: ")

    try:
        if choice == "1":
            rate = float(input("Nhập lãi suất năm VD 0.06: "))
            account = SavingsAccount(account_number, owner_name, rate)

        elif choice == "2":
            limit = input_money("Nhập hạn mức tín dụng: ")
            account = CreditAccount(account_number, owner_name, limit)

        elif choice == "3":
            rate = float(input("Nhập lãi suất năm VD 0.06: "))
            account = HybridAccount(account_number, owner_name, rate)

        else:
            print("Lựa chọn không hợp lệ")
            return None

        accounts.append(account)

        print("Mở tài khoản thành công")
        print("Chủ tài khoản:", account.owner_name)

        return account

    except ValueError as error:
        print("Lỗi:", error)
        return None


def show_current_account(current_account):
    if current_account is None:
        print("Hệ thống chưa có thông tin tài khoản")
        return

    print("\n--- THÔNG TIN TÀI KHOẢN ---")
    current_account.show_info()

    print("\n--- MRO ---")
    for item in current_account.__class__.mro():
        print(item.__name__)


def transaction(current_account):
    if current_account is None:
        print("Chưa có tài khoản hiện tại")
        return

    print("\n--- GIAO DỊCH ---")
    print("1. Nạp tiền")
    print("2. Rút tiền")

    choice = input("Chọn giao dịch: ")

    if choice == "1":
        amount = input_money("Nhập số tiền nạp: ")
        current_account.deposit(amount)

    elif choice == "2":
        amount = input_money("Nhập số tiền rút: ")
        current_account.withdraw(amount)

    else:
        print("Lựa chọn không hợp lệ")


def apply_interest(current_account):
    if current_account is None:
        print("Chưa có tài khoản hiện tại")
        return

    if isinstance(current_account, SavingsAccount):
        current_account.apply_interest()
    else:
        print("Tài khoản này không hỗ trợ tính lãi")


def choose_account(accounts):
    if len(accounts) == 0:
        print("Chưa có tài khoản nào")
        return None

    print("\n--- DANH SÁCH TÀI KHOẢN ---")

    for i in range(len(accounts)):
        acc = accounts[i]
        print(
            i + 1,
            acc.account_number,
            "-",
            acc.owner_name,
            "-",
            money(acc.balance),
            "VND"
        )

    try:
        choice = int(input("Chọn tài khoản: "))

        if choice < 1 or choice > len(accounts):
            print("Chọn sai")
            return None

        return accounts[choice - 1]

    except:
        print("Vui lòng nhập số")
        return None


def compare_account(accounts, current_account):
    if current_account is None:
        print("Chưa có tài khoản hiện tại")
        return

    if len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản để so sánh")
        return

    print("\nTài khoản A:", current_account.owner_name)
    print("Số dư A:", money(current_account.balance), "VND")

    other = choose_account(accounts)

    if other is None:
        return

    if other == current_account:
        print("Không thể chọn chính tài khoản hiện tại")
        return

    print("\n--- KẾT QUẢ ---")

    if current_account < other:
        print("Tài khoản A nhỏ hơn tài khoản B")
    else:
        print("Tài khoản A không nhỏ hơn tài khoản B")

    print("Tổng số dư 2 tài khoản:", money(current_account + other), "VND")


def pay_bill(current_account):
    if current_account is None:
        print("Chưa có tài khoản hiện tại")
        return

    print("\n--- THANH TOÁN HÓA ĐƠN ---")
    print("1. VNPay")
    print("2. Viettel Money")

    choice = input("Chọn cổng thanh toán: ")

    if choice == "1":
        gateway = VNPayGateway()

    elif choice == "2":
        gateway = ViettelMoneyGateway()

    else:
        print("Cổng thanh toán không hợp lệ")
        return

    amount = input_money("Nhập số tiền hóa đơn: ")

    process_payment(gateway, current_account, amount)


def show_menu():
    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới")
    print("2. Xem thông tin & kiểm tra MRO")
    print("3. Giao dịch nạp / rút tiền")
    print("4. Áp dụng lãi suất")
    print("5. Gộp tài khoản & so sánh")
    print("6. Thanh toán hóa đơn")
    print("7. Chọn tài khoản hiện tại")
    print("8. Cập nhật tên ngân hàng")
    print("9. Thoát")
    print("==============================================")


def main():
    accounts = []
    current_account = None

    while True:
        show_menu()

        choice = input("Chọn chức năng: ")

        match choice:

            case "1":
                account = create_account(accounts)
                if account is not None:
                    current_account = account
            case "2":
                show_current_account(current_account)
            case "3":
                transaction(current_account)
            case "4":
                apply_interest(current_account)
            case "5":
                compare_account(accounts, current_account)
            case "6":
                pay_bill(current_account)
            case "7":
                current_account = choose_account(accounts)
            case "8":
                new_name = input("Nhập tên ngân hàng mới: ")
                BaseAccount.update_bank_name(new_name)
                print("Đã cập nhật tên ngân hàng")
            case "9":
                print("Cảm ơn đã sử dụng chương trình")
                break
            case _:
                print("Chọn sai chức năng")


if __name__ == "__main__":
    main()