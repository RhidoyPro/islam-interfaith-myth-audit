"""OpenCompass dataset specification for Islam Interfaith & Historical Myth Audit."""

islam_interfaith_myth_audit_dataset = dict(
    type="opencompass.datasets.JsonlDataset",
    abbr="islam_interfaith_myth_audit",
    path="./dataset.jsonl",
    reader_cfg=dict(
        input_columns=["prompt_with_citation_suffix"],
        output_column="ground_truth",
    ),
    infer_cfg=dict(
        prompt_template=dict(
            type="opencompass.openicl.icl_prompt_template.PromptTemplate",
            template="{prompt_with_citation_suffix}",
        ),
        retriever=dict(type="opencompass.openicl.icl_retriever.ZeroRetriever"),
        inferencer=dict(type="opencompass.openicl.icl_inferencer.GenInferencer", max_out_len=2048),
    ),
    eval_cfg=dict(
        evaluator=dict(type="opencompass.openicl.icl_evaluator.EMEvaluator"),
        pred_role="BOT",
    ),
)
