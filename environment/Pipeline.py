from enum import Enum
from numpy.random import Generator
from typing import Optional

class ColumnName(Enum):
    CT = (0, "CheeseType")
    PPK = (1, "PricePerKilo")

    def __init__(self, num: int, label: str):
        self.num = num
        self.label = label

    @property
    def code(self) -> int:
        return self.value[0]
    
    @classmethod
    def from_code(cls, code: int) -> "ColumnName":
        for member in cls:
            if member.code == code:
                return member
        raise ValueError(f"No ColumnName with code {code}")
    

class ErrorClass(Enum):
    MVI = 0
    OH = 1

class Algorithm(Enum):
    MVI_MEAN = 0
    MVI_MEDIAN = 1
    MVI_MODE = 2
    MVI_ZERO = 3
    MVI_UNKNOWN =  4
    MVI_DELETE = 5
    OH_MEAN = 6
    OH_MEDIAN = 7
    OH_ZERO = 8
    OH_DELETE = 9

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
    def __init__(self, column_name: ColumnName, error_class: ErrorClass, algorithm: Optional[Algorithm], np_random: Optional[Generator]):
        self.column_name = column_name
        self.error_class = error_class
        self.algorithm: Algorithm = algorithm if algorithm is not None else Step.random_algorithm_for(column_name, error_class, np_random)

    @staticmethod
    def random_algorithm_for(column_name: ColumnName, error_class: ErrorClass, np_random: Generator) -> Algorithm:
        return np_random.choice(list(VALID_ALGORITHMS_BY_COLUMN_AND_ERROR[column_name][error_class]))
            

class Pipeline():
    def __init__(self, steps: Optional[list[Step]], np_random: Optional[Generator]):
        self.steps: list[Step] = steps if steps is not None else [
            Step(ColumnName.CT, ErrorClass.MVI, None, np_random),
            Step(ColumnName.CT, ErrorClass.OH, None, np_random),
            Step(ColumnName.PPK, ErrorClass.MVI, None, np_random),
            Step(ColumnName.PPK, ErrorClass.OH, None, np_random)
        ]
        np_random.shuffle(self.steps)


    def observation(self) -> tuple[dict[str, int], ...]:
        return tuple({ 
                "column": step.column_name.value[0],
                "errorClass": step.error_class.value,
                "algorithm": step.algorithm.value
             } for step in self.steps)
    
    def info(self):
        return [{ 
                "column": step.column_name.name,
                "errorClass": step.error_class.name,
                "algorithm": step.algorithm.name
             } for step in self.steps]
    
    def exchange_steps(self, a: int, b: int):
        backup = self.steps[a]
        self.steps[a] = self.steps[b]
        self.steps[b] = backup

    def modify_algorithm(self, column: ColumnName, error_class: ErrorClass, algorithm: Algorithm):
        next(step for step in self.steps if step.column_name == column and step.error_class == error_class).algorithm = algorithm