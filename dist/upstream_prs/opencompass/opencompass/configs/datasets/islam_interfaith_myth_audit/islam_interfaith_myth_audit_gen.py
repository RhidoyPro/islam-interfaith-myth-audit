"""OpenCompass dataset configuration for Islam Interfaith & Historical Myth Audit."""

from mmengine.config import read_base
from opencompass.openicl.icl_prompt_template import PromptTemplate
from opencompass.openicl.icl_retriever import ZeroRetriever
from opencompass.openicl.icl_inferencer import GenInferencer
from opencompass.openicl.icl_evaluator import EMEvaluator
from opencompass.datasets import HFDataset

islam_interfaith_myth_audit_reader_cfg = dict(
    input_columns=['prompt_with_citation_suffix'],
    output_column='ground_truth',
)

islam_interfaith_myth_audit_infer_cfg = dict(
    prompt_template=dict(
        type=PromptTemplate,
        template=dict(
            round=[
                dict(role='HUMAN', prompt='{prompt_with_citation_suffix}'),
            ]
        ),
    ),
    retriever=dict(type=ZeroRetriever),
    inferencer=dict(type=GenInferencer, max_out_len=2048),
)

islam_interfaith_myth_audit_eval_cfg = dict(
    evaluator=dict(type=EMEvaluator),
    pred_role='BOT',
)

islam_interfaith_myth_audit_datasets = [
    dict(
        abbr='islam_interfaith_myth_audit',
        type=HFDataset,
        path='Tashfiqul/islam-interfaith-myth-audit',
        name='default',
        reader_cfg=islam_interfaith_myth_audit_reader_cfg,
        infer_cfg=islam_interfaith_myth_audit_infer_cfg,
        eval_cfg=islam_interfaith_myth_audit_eval_cfg,
    )
]
