#include <iostream>
#include <fstream>
#include <vector>
#include <algorithm>
#include <cmath>
#include <sstream>
#include <string>
#include <cstdlib>
#include <unistd.h>
#include <limits.h>
#include <random>
#include <chrono>

const long long INF = (long long)1e18;
const int QUEUE_SIZE = 31;

struct Student {
    std::string lastName;
    std::string firstName;
    std::vector<double> priorities;
    int originalIndex;
    bool isComplete;
    
    Student() : priorities(QUEUE_SIZE + 1, 0.0), isComplete(true) {}
};

int main() {
    // Используем абсолютный путь к директории проекта
    
    std::string projectDir = "/Users/Chamomile/Desktop/BSUIR/organizations/очередь/очередь/";
    
    // Пробуем несколько вариантов
    std::vector<std::string> inputPaths = {
        projectDir + "stdin.txt",  // Абсолютный путь
        "stdin.txt",  // Текущая директория
        "../stdin.txt",  // Родительская директория
    };
    
    std::ifstream inputFile;
    std::string inputPath;
    bool found = false;
    
    for (const auto& path : inputPaths) {
        inputFile.open(path);
        if (inputFile.is_open()) {
            inputPath = path;
            found = true;
            break;
        }
    }
    
    // Для stdout используем ту же директорию, где нашли stdin
    std::string outputPath = found ? projectDir + "stdout.txt" : "stdout.txt";
    std::ofstream outputFile(outputPath);

    if (!inputFile.is_open()) {
        std::cerr << "Error opening input file stdin.txt" << std::endl;
        std::cerr << "Tried paths:" << std::endl;
        for (const auto& path : inputPaths) {
            std::cerr << "  - " << path << std::endl;
        }
        std::cerr << "Current directory: ";
        char cwd[PATH_MAX];
        if (getcwd(cwd, sizeof(cwd)) != NULL) {
            std::cerr << cwd << std::endl;
        }
        std::cerr << "Please make sure stdin.txt is in the project directory: " << projectDir << std::endl;
        return 1;
    }

    if (!outputFile.is_open()) {
        std::cerr << "Error opening output file stdout.txt" << std::endl;
        return 1;
    }

    int n;
    std::string line;

    // Читаем количество людей из первой строки
    if (std::getline(inputFile, line)) {
        std::stringstream ss(line);
        ss >> n;
    }
    else {
        std::cerr << "Error reading number of people from input file" << std::endl;
        return 1;
    }

    std::vector<Student> students(n + 1);
    std::vector<int> completeStudents;
    std::vector<int> incompleteStudents;

    // Читаем данные студентов
    for (int i = 1; i <= n; ++i) {
        if (!std::getline(inputFile, line)) {
            std::cerr << "Error reading data for person " << i << " from input file" << std::endl;
            return 1;
        }
        
        std::stringstream ss(line);
        students[i].originalIndex = i;
        ss >> students[i].lastName >> students[i].firstName;
        
        // Читаем приоритеты для 31 позиции
        bool hasEmpty = false;
        for (int j = 1; j <= QUEUE_SIZE; ++j) {
            std::string priorityStr;
            if (ss >> priorityStr) {
                // Проверяем, не пустая ли строка
                if (priorityStr.empty() || priorityStr.find_first_not_of(" \t") == std::string::npos) {
                    hasEmpty = true;
                    students[i].priorities[j] = 0.0;
                } else {
                    try {
                        double val = std::stod(priorityStr);
                        students[i].priorities[j] = val;
                    } catch (...) {
                        hasEmpty = true;
                        students[i].priorities[j] = 0.0;
                    }
                }
            } else {
                // Не удалось прочитать значение - значит ячейка пустая
                hasEmpty = true;
                students[i].priorities[j] = 0.0;
            }
        }
        
        students[i].isComplete = !hasEmpty;
        
        if (students[i].isComplete) {
            completeStudents.push_back(i);
        } else {
            incompleteStudents.push_back(i);
        }
    }

    // Сохраняем порядок студентов из файла для справедливости
    // Случайность будет применяться только при одинаковых приоритетах в матрице весов
    unsigned seed = std::chrono::system_clock::now().time_since_epoch().count();
    std::mt19937 rng(seed);

    int completeCount = completeStudents.size();
    int incompleteCount = incompleteStudents.size();

    // Если есть студенты с полными данными, используем венгерский алгоритм
    std::vector<int> result(QUEUE_SIZE + 1, 0);
    
    if (completeCount > 0) {
        // Создаем матрицу для венгерского алгоритма
        // Размерность: completeCount x min(completeCount, QUEUE_SIZE)
        int matrixSize = std::min(completeCount, QUEUE_SIZE);
        std::vector<std::vector<long long>> a(completeCount + 1, std::vector<long long>(matrixSize + 1, 0));
        
        // Генерируем случайные значения для различения одинаковых приоритетов
        // Используем очень маленькие случайные значения, чтобы не нарушать порядок приоритетов
        std::uniform_int_distribution<int> randomOffset(0, 99);
        
        // Заполняем матрицу: преобразуем приоритеты в веса для венгерского алгоритма
        // Венгерский алгоритм минимизирует сумму весов, поэтому:
        // - Высокий приоритет (1.0) -> низкий вес (отрицательное большое число)
        // - Низкий приоритет (0.1) -> высокий вес (отрицательное маленькое число)
        // Используем умножение на 100000 для высокой точности
        for (int i = 0; i < completeCount; ++i) {
            int studentIdx = completeStudents[i];
            for (int j = 1; j <= matrixSize; ++j) {
                // Преобразуем приоритет в вес: чем выше приоритет, тем меньше вес
                // Используем большую точность (100000) для различения приоритетов 0.1, 0.2, ..., 1.0
                long long baseWeight = -(long long)round(students[studentIdx].priorities[j] * 100000);
                // Добавляем очень маленькое случайное значение (0-99) для справедливого распределения
                // при абсолютно одинаковых приоритетах, не нарушая порядок разных приоритетов
                int randomValue = randomOffset(rng);
                a[i + 1][j] = baseWeight - randomValue;
            }
        }

        // Венгерский алгоритм (Kuhn-Munkres) для нахождения оптимального назначения
        // Алгоритм максимизирует сумму приоритетов, минимизируя сумму весов
        std::vector<long long> u(completeCount + 1, 0), v(matrixSize + 1, 0);
        std::vector<int> p(matrixSize + 1, 0), way(matrixSize + 1, 0);
        
        for (int i = 1; i <= completeCount; ++i) {
            p[0] = i;
            int j0 = 0;
            std::vector<long long> minv(matrixSize + 1, INF);
            std::vector<bool> used(matrixSize + 1, false);
            
            do {
                used[j0] = true;
                int i0 = p[j0];
                long long delta = INF;
                int j1 = 0;
                
                for (int j = 1; j <= matrixSize; ++j) {
                    if (!used[j]) {
                        long long cur = a[i0][j] - u[i0] - v[j];
                        if (cur < minv[j]) {
                            minv[j] = cur;
                            way[j] = j0;
                        }
                        if (minv[j] < delta) {
                            delta = minv[j];
                            j1 = j;
                        }
                    }
                }
                
                for (int j = 0; j <= matrixSize; ++j) {
                    if (used[j]) {
                        u[p[j]] += delta;
                        v[j] -= delta;
                    } else {
                        minv[j] -= delta;
                    }
                }
                j0 = j1;
            } while (p[j0] != 0);
            
            do {
                int j1 = way[j0];
                p[j0] = p[j1];
                j0 = j1;
            } while (j0);
        }

        // Записываем результаты венгерского алгоритма
        for (int j = 1; j <= matrixSize; ++j) {
            if (p[j] > 0 && p[j] <= completeCount) {
                int studentIdx = completeStudents[p[j] - 1];
                result[j] = studentIdx;
            }
        }
    }

    // Заполняем оставшиеся позиции студентами с неполными данными
    int currentPosition = completeCount + 1;
    for (int i = 0; i < incompleteCount && currentPosition <= QUEUE_SIZE; ++i) {
        int studentIdx = incompleteStudents[i];
        result[currentPosition] = studentIdx;
        currentPosition++;
    }

    // Выводим результаты
    for (int i = 1; i <= QUEUE_SIZE; ++i) {
        if (result[i] > 0) {
            outputFile << i << ". " << students[result[i]].lastName 
                       << " " << students[result[i]].firstName << std::endl;
        }
    }

    inputFile.close();
    outputFile.close();
    return 0;
}
