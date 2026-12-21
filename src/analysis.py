def check_distance(distance, limit):
    """根據距離判斷使用者狀態。"""

    if distance is None:
        return "未收到回波"

    elif distance < limit:
        return "距離過近"

    elif distance < 50:
        return "距離偏近"

    else:
        return "距離正常"


def recursive_sum(numbers):
    """使用遞迴計算數列總和。"""

    # 終止條件一：沒有資料
    if len(numbers) == 0:
        return 0

    # 終止條件二：只剩一筆資料
    if len(numbers) == 1:
        return numbers[0]

    # 將資料分成左右兩半
    middle = len(numbers) // 2

    # 遞迴計算左右兩半的總和
    return (
        recursive_sum(numbers[:middle])
        + recursive_sum(numbers[middle:])
    )


def calculate_average(numbers):
    """計算平均值。"""

    if len(numbers) == 0:
        return None

    total = recursive_sum(numbers)

    return total / len(numbers)


def show_statistics(history):
    """統計最近感測資料的平均值與最大最小值。"""

    for key, name in [
        ("temp", "溫度"),
        ("hum", "濕度"),
        ("distance", "距離")
    ]:

        numbers = []

        for data in history:

            value = data.get(key)

            if value is not None:
                numbers.append(value)

        if numbers:

            average = calculate_average(numbers)

            print(f"{name}平均值：{average:.2f}")
            print(f"{name}最大值：{max(numbers):.2f}")
            print(f"{name}最小值：{min(numbers):.2f}")