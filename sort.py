import os
import multiprocessing # многопроцессность 多进程

# Сортировка одного блока данных и запись во временный файл
# 对单个数据块排序并写入临时文件
def sort_data(num_list, temp_path): #num_list：一块里有多少数字，
    num_list.sort() #стандартная сортировка Python 排序
    f = open(temp_path, 'w')
    for n in num_list:
        f.write(str(n) + '\n') #
    f.close()

# Чтение файла в список целых чисел
# 定义一个函数，作用是读文件，并返回数字列表
def read_file_to_list(file_path):
    num_list = []#Создаём пустой список для хранения чисел.
    f = open(file_path)
    for line in f:
        num_list.append(int(line))
    f.close()
    return num_list

# 函数接收两个已经排好序的列表，返回一个合并后仍然有序的总列表。
# принимает два уже отсортированных списка и возвращает один общий отсортированный список.
def merge_two_list(list1, list2):
    res = []
    i = 0
    j = 0
    while i < len(list1) and j < len(list2):
        if list1[i] < list2[j]:
            res.append(list1[i])
            i = i + 1
        else:
            res.append(list2[j])
            j = j + 1
    while i < len(list1):
        res.append(list1[i])
        i = i + 1
    while j < len(list2):
        res.append(list2[j])
        j = j + 1
    return res

# Последовательное слияние всех упорядоченных списков
# 合并多个有序列表
def merge_all_lists(lists):
    # Поочерёдное слияние пар списков
    # 逐个两两合并
    result = lists[0]
    for k in range(1, len(lists)):
        result = merge_two_list(result, lists[k])
    return result

# Основная функция
def start_sort(file_path, one_batch_size):
    if not os.path.exists(file_path):
        print("Файл не найден")
        return
    temp_files = [] #存所有临时文件名
    pool = multiprocessing.Pool(multiprocessing.cpu_count()) # 多进程池
    task_list = []
    current_batch = []
    file_index = 0 #临时文件编号

    # Построчное чтение и разделение на блоки (контроль памяти)
    # 逐行分块，控制内存
    f = open(file_path)
    #Читаем файл, текст в числа и в current_batch
    for line in f:
        line = line.strip()
        if line == '':
            continue
        number = int(line)
        current_batch.append(number)
    #Когда достигнут размер one_batch_size создаём временный файл
        if len(current_batch) >= one_batch_size:
            temp_name = file_path + ".tmp" + str(file_index)
            temp_files.append(temp_name)
            task_list.append(pool.apply_async(sort_data, (current_batch, temp_name)))
            current_batch = []
            file_index = file_index + 1
    f.close()

    # Обработка последнего неполного блока
    # 处理最后一块数据
    if len(current_batch) > 0:
        temp_name = file_path + ".tmp" + str(file_index)
        temp_files.append(temp_name)
        task_list.append(pool.apply_async(sort_data, (current_batch, temp_name)))
    print("Разбито на блоков:", len(temp_files))
    for t in task_list:
        t.get()
    pool.close()
    pool.join()

    # Чтение всех временных файлов в память
    # 读取所有有序临时文件到列表中
    all_ordered = []
    for path in temp_files: #循环遍历每一个临时文件 Перебираются все временные файлы по очереди.
        data = read_file_to_list(path)
        all_ordered.append(data)
    final_data = merge_all_lists(all_ordered)
    # Запись результата в файл 打开一个新文件用来写结果
    result_file = open(file_path + ".sorted", 'w')
    for num in final_data:
        result_file.write(str(num) + '\n') # числа в текст и переход на новую строку
    result_file.close()
    # Удаление временных файлов
    # 删除临时文件
    for tp in temp_files:
        if os.path.exists(tp):
            os.remove(tp)
    print("Сортировка завершена! Результат в файле:", file_path + ".sorted")

if __name__ == "__main__":
    my_file = "random_numbers.txt"
    batch = 10000
    start_sort(my_file, batch)