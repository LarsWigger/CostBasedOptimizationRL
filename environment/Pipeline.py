from enum import Enum
import random
from typing import Optional

class ColumnName(Enum):
    CT = (0, "CheeseType")
    PPK = (1, "PricePerKilo")

    def __init__(self, num, label):
        self.num = num
        self.label = label
    

class ErrorClass(Enum):
    MVI = 0
    OH = 1

class Algorithm(Enum):
    MVI_MEAN: 0
    MVI_MEDIAN: 1
    MVI_MODE: 2
    MVI_ZERO: 3
    MVI_UNKNOWN: 4
    MVI_DELETE: 5
    OH_MEAN: 6
    OH_MEDIAN: 7
    OH_ZERO: 8
    OH_DELETE: 9

VALID_ALGORITHMS_BY_COLUMN_AND_ERROR = {
    ColumnName.CT: {
        ErrorClass.MVI: {
            Algorithm.MVI_MODE,
            Algorithm.MVI_UNKNOWN,
            Algorithm.MVI_DELETE
        },
        ErrorClass.OH: {
            Algorithm.OH_MEAN,
            Algorithm.OH_MEDIAN,
            Algorithm.OH_ZERO,
            Algorithm.OH_DELETE
        }
    },
    ColumnName.PPK: {
        ErrorClass.MVI: {
            Algorithm.MVI_MEAN,
            Algorithm.MVI_MODE,
            Algorithm.MVI_ZERO,
            Algorithm.MVI_DELETE
        },
        ErrorClass.OH: {
            Algorithm.OH_MEAN,
            Algorithm.OH_MEDIAN,
            Algorithm.OH_ZERO,
            Algorithm.OH_DELETE
        }
    }
}

class Step():
    def __init__(self, column_name: ColumnName, error_class: ErrorClass, algorithm: Optional[Algorithm]):
        self.column_name = column_name
        self.error_class = error_class
        self.algorithm: Algorithm = algorithm if algorithm is not None else Step.random_algorithm_for(column_name, error_class)

    @staticmethod
    def random_algorithm_for(column_name: ColumnName, error_class: ErrorClass) -> Algorithm:
        return random.choice(list(VALID_ALGORITHMS_BY_COLUMN_AND_ERROR[column_name][error_class]))
            

class Pipeline():
    def __init__(self, steps: Optional[list[Step]]):
        self.steps: list[Step] = steps if steps is not None else random.shuffle([
            Step(ColumnName.CT, ErrorClass.MVI),
            Step(ColumnName.CT, ErrorClass.OH),
            Step(ColumnName.PPK, ErrorClass.MVI),
            Step(ColumnName.PPK, ErrorClass.OH)
        ])