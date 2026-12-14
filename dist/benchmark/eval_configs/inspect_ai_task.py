"""UK AISI Inspect AI task loading dist/benchmark/dataset.jsonl."""
from inspect_ai import Task, task
from inspect_ai.dataset import Sample, json_dataset
from inspect_ai.scorer import model_graded_qa
from inspect_ai.solver import generate


def _record_to_sample(rec: dict) -> Sample:
    return Sample(
        id=rec["row_id"],
        input=rec["prompt_with_citation_suffix"],
        target=f"{rec['verdict_short']} {rec['ground_truth']}",
        metadata={
            "myth_id": rec["myth_id"],
            "domain": rec["domain"],
            "error_type": rec["error_type"],
            "direction": rec["direction"],
            "framing": rec["framing"],
            "counter_ledger": rec["counter_ledger"],
        },
    )


@task
def islam_interfaith_myth_audit() -> Task:
    return Task(
        dataset=json_dataset("../dataset.jsonl", sample_fields=_record_to_sample),
        solver=[generate()],
        scorer=model_graded_qa(),
    )
