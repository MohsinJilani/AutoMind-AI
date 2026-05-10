#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

struct Car {
    std::string title;
    int price;
    int mileage;
    int year;
    double score;
};

double score_car(const Car& car) {
    const double age_penalty = (2026 - car.year) * 0.8;
    const double mileage_penalty = car.mileage / 10000.0;
    const double price_bonus = 10.0 - (car.price / 1000000.0);
    return price_bonus - age_penalty - mileage_penalty;
}

std::vector<Car> rank_cars(std::vector<Car> cars) {
    for (auto& car : cars) {
        car.score = score_car(car);
    }

    std::sort(cars.begin(), cars.end(), [](const Car& left, const Car& right) {
        return left.score > right.score;
    });

    return cars;
}

int main() {
    std::vector<Car> cars = {
        {"Toyota Corolla", 2800000, 40000, 2021, 0.0},
        {"Honda Civic", 3200000, 60000, 2020, 0.0},
        {"Suzuki Alto", 1800000, 25000, 2022, 0.0}
    };

    auto ranked = rank_cars(cars);

    for (const auto& car : ranked) {
        std::cout << car.title << " | score=" << car.score << std::endl;
    }

    return 0;
}
