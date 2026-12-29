
import subprocess

from pathlib import Path

from django.conf import settings
from django.db import transaction

from apps.repositories.models import Repository

from .exceptions import (
    ActiveAnalysisExists,
    RepositoryNotFound,
)
from .models import (
    AnalysisJob,
    AnalysisStatus,
)


class AnalysisService:

    @classmethod
    def start_analysis(cls, user, repository_id):

        repository = cls._get_repository(
            user,
            repository_id,
        )

        active_job = cls._get_active_job(
            repository,
        )

        if active_job:
            raise ActiveAnalysisExists(active_job)

        return cls._create_analysis_job(
            repository,
        )

    @classmethod
    def _get_repository(cls, user, repository_id):

        repository = Repository.objects.filter(
            id=repository_id,
            user=user,
        ).first()

        if repository is None:
            raise RepositoryNotFound(
                "Repository not found."
            )

        return repository

    @classmethod
    def _get_active_job(cls, repository):

        return AnalysisJob.objects.filter(
            repository=repository,
            status__in=[
                AnalysisStatus.PENDING,
                AnalysisStatus.CLONING,
                AnalysisStatus.INDEXING,
                AnalysisStatus.ANALYZING,
                AnalysisStatus.AI_PROCESSING,
            ],
        ).first()

    @classmethod
    def _create_analysis_job(cls, repository):

        analysis_job = AnalysisJob.objects.create(
            repository=repository,
            status=AnalysisStatus.PENDING,
            branch=repository.default_branch,
            commit_sha="",
            analysis_version=settings.ANALYSIS_ENGINE_VERSION,
        )

        transaction.on_commit(
            cls._trigger_worker
        )

        return analysis_job

    @classmethod
    def _trigger_worker(cls):

        print(
            "TRIGGER WORKER CALLBACK EXECUTED",
            flush=True,
        )

        analysis_engine_path = (
            Path(settings.BASE_DIR).parent
            / "analysis_engine"
        )

        worker_python = (
            analysis_engine_path.parent
            / ".venv"
            / "bin"
            / "python"
        )

        print(
            f"Worker directory: {analysis_engine_path}",
            flush=True,
        )

        print(
            f"Worker Python: {worker_python}",
            flush=True,
        )

        print(
            f"Worker directory exists: {analysis_engine_path.exists()}",
            flush=True,
        )

        print(
            f"Worker Python exists: {worker_python.exists()}",
            flush=True,
        )

        try:

            if not worker_python.exists():
                raise FileNotFoundError(
                    f"Analysis Engine Python not found: {worker_python}"
                )

            process = subprocess.Popen(
                [
                    str(worker_python),
                    "-m",
                    "services.worker",
                ],
                cwd=analysis_engine_path,
            )

            print(
                f"Worker process launched. PID: {process.pid}",
                flush=True,
            )

        except Exception as error:

            print(
                f"Worker launch failed: {error}",
                flush=True,
            )

