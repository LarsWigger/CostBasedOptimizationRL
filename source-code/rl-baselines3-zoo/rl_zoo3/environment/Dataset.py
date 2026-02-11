import pandas as pd
from rl_zoo3.environment.Pipeline import Pipeline, Algorithm, VALID_ALGORITHMS_BY_COLUMN_AND_ERROR
from typing import Callable
from numpy.random import Generator
from pathlib import Path

def _load_dataset(path: Path):
        df = pd.read_csv(path, index_col=0)
        df["CheeseName"] = df["CheeseName"].astype("string")
        df["CheeseType"] = df["CheeseType"].astype("string")
        return df

HERE = Path(__file__).resolve().parent

dataset_with_errors = _load_dataset(HERE / "dataset_with_errors.csv")
dataset_ground_truth = _load_dataset(HERE / "dataset_ground_truth.csv")

_ALGORITHMS: dict[Algorithm,Callable[[pd.DataFrame, str],pd.DataFrame]] = {
         Algorithm.MVI_ZERO: lambda df, column_name: df.assign(**{column_name: df[column_name].fillna(0)}),
         Algorithm.MVI_MEAN: lambda df, column_name:  df.assign(**{column_name: df[column_name].fillna(df[column_name].mean())}),
         Algorithm.MVI_MEDIAN: lambda df, column_name:  df.assign(**{column_name: df[column_name].fillna(df[column_name].median())}),
         Algorithm.MVI_MODE: lambda df, column_name:  df.assign(**{column_name: df[column_name].fillna(df[column_name].mode())}),
         Algorithm.MVI_UNKNOWN: lambda df, column_name:  df.assign(**{column_name: df[column_name].fillna("Unknown")}),
         Algorithm.MVI_DELETE : lambda df, column_name: df,
         Algorithm.OH_DELETE : lambda df, column_name: df,
         Algorithm.OH_MEAN : lambda df, column_name: df,
         Algorithm.OH_MEDIAN : lambda df, column_name: df,
         Algorithm.OH_ZERO : lambda df, column_name: df
    }

class DatasetSample():

    def __init__(self, sample_size: int | None = None, df: None | tuple[pd.DataFrame, pd.DataFrame] = None, np_random: Generator | None = None):
        self.dataset_with_errors = df[0] if df is not None else dataset_with_errors.sample(n=sample_size, random_state=np_random).sort_index()
        self.dataset_ground_truth = df[0] if df is not None else dataset_ground_truth[dataset_ground_truth.index.isin(self.dataset_with_errors.index)]

    def _mismatch_count(self, column_name: str):
        return (self.dataset_with_errors[column_name].fillna("") != self.dataset_ground_truth[column_name]).sum()
    
    def execute_pipeline(self, pipeline: Pipeline) -> "DatasetSample":
        new_df = self.dataset_with_errors
        for step in pipeline.steps:
            assert step.algorithm in VALID_ALGORITHMS_BY_COLUMN_AND_ERROR[step.column_name][step.error_class]
            new_df = _ALGORITHMS[step.algorithm](new_df, step.column_name.label)
        return DatasetSample(df=(new_df, self.dataset_ground_truth))
    
    def error_score(self) -> int:
         return self._mismatch_count("CheeseType") + self._mismatch_count("PricePerKilo")
