"""MLflow setup that still works after the repo is cloned somewhere else."""
import os
import sqlite3
from contextlib import contextmanager

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
import mlflow

DB = "mlflow.db"
ARTIFACTS = "mlartifacts"
EXPERIMENT = "halden-router"


def setup():
    """Use a local database. Call this from the repo folder."""
    mlflow.set_tracking_uri(f"sqlite:///{DB}")
    if mlflow.get_experiment_by_name(EXPERIMENT) is None:
        mlflow.create_experiment(EXPERIMENT, artifact_location=ARTIFACTS)
        # MLflow stores this folder as an absolute path, which breaks in a clone
        # and publishes the author's folder names. Store it as a relative path.
        con = sqlite3.connect(DB)
        with con:
            con.execute("UPDATE experiments SET artifact_location = ?", (ARTIFACTS,))
        con.execute("VACUUM")  # also clears the old path from the file itself
        con.close()
    mlflow.set_experiment(EXPERIMENT)


@contextmanager
def run(name, **tags):
    """Log one run. Once it succeeds, older runs with the same name are retired,
    so rerunning the notebook doesn't pile up duplicates."""
    old = mlflow.search_runs(experiment_names=[EXPERIMENT], output_format="list",
                             filter_string=f"attributes.run_name = '{name}'")
    with mlflow.start_run(run_name=name, tags={"mlflow.source.name": "halden.ipynb", **tags}) as active:
        yield active
    for r in old:
        mlflow.delete_run(r.info.run_id)
