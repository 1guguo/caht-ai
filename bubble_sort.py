def bubble_sort(arr):
    n = len(arr)  # 外层循环控制所有可能的轮次（最多 n-1 次）
    for i in range(n - 1):
        swapped = False  # 标记本轮是否发生过交换
        for j in range(n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True  # 如果某一趟没有发生任何交换，说明已经排好序了，提前结束
        if not swapped:
            break
    return arr