import pandas as pd
from Pipeline import Pipeline, Algorithm
from typing import Callable

def _load_dataset(path: str):
        df = pd.read_csv(path, index_col=0)
        df["CheeseName"] = df["CheeseName"].astype("string")
        df["CheeseType"] = df["CheeseType"].astype("string")
        return df

dataset_with_errors = _load_dataset("environment/dataset_with_errors.csv")
dataset_ground_truth = _load_dataset("environment/dataset_ground_truth.csv")

_ALGORITHMS: dict[Algorithm,Callable[[pd.DataFrame, str],pd.DataFrame]] = {
         Algorithm.MVI_ZERO: lambda df, column_name: df.assign(column_name=df[column_name].fillna(0)),
         Algorithm.MVI_MEAN: lambda df, column_name:  df.assign(column_name=df[column_name].fillna(df[column_name].mode())),
         Algorithm.MVI_MEDIAN: lambda df, column_name:  df.assign(column_name=df[column_name].fillna(df[column_name].mode())),
         Algorithm.MVI_MODE: lambda df, column_name:  df.assign(column_name=df[column_name].fillna(df[column_name].mode())),
    }

class DatasetSample():

    def __init__(self, sample_size: int):
        self.dataset_with_errors = dataset_with_errors.sample(n=sample_size).sort_index()
        self.dataset_ground_truth = dataset_ground_truth[dataset_ground_truth.index.isin(self.dataset_with_errors.index)]

    def _mismatch_count(self, column_name: str):
        return (self.dataset_with_errors[column_name].fillna("") != self.dataset_ground_truth[column_name]).sum()
    
    def execute_pipeline(self, pipeline: Pipeline):
        new_df = self.dataset_with_errors
        for step in pipeline.steps:
            new_df = _ALGORITHMS[step.algorithm](new_df, step.column_name.label)
        return new_df
              
    
sample = DatasetSample(6)

print(sample.dataset_with_errors.head(10))
print(sample.dataset_ground_truth.head(10))
print(sample.error_count())