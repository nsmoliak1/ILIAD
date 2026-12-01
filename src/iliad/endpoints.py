"""The 22 TDC ADMET endpoints with task type, metric and target unit."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Endpoint:
    """One TDC ADMET benchmark endpoint."""

    name: str
    task: str
    metric: str
    unit: str

    @property
    def is_regression(self) -> bool:
        """True for a continuous target."""
        return self.task == "regression"

    @property
    def lower_is_better(self) -> bool:
        """True when a smaller metric value is better."""
        return self.metric == "mae"

    @property
    def metric_key(self) -> str:
        """Upper-case metric token, e.g. "MAE"."""
        return self.metric.upper()

    @property
    def target_metric(self) -> str:
        """Direction-prefixed metric as TDC names it, e.g. "decrease_MAE"."""
        direction = "decrease" if self.lower_is_better else "increase"
        return f"{direction}_{self.metric_key}"


_ENDPOINTS: tuple[Endpoint, ...] = (
    Endpoint("caco2_wang", "regression", "mae", "cm/s"),
    Endpoint("lipophilicity_astrazeneca", "regression", "mae", "log-ratio"),
    Endpoint("solubility_aqsoldb", "regression", "mae", "log mol/L"),
    Endpoint("ppbr_az", "regression", "mae", "%"),
    Endpoint("ld50_zhu", "regression", "mae", "log(1/(mol/kg))"),
    Endpoint("vdss_lombardo", "regression", "spearman", "L/kg"),
    Endpoint("half_life_obach", "regression", "spearman", "hr"),
    Endpoint("clearance_hepatocyte_az", "regression", "spearman", "uL.min-1.(10^6 cells)-1"),
    Endpoint("clearance_microsome_az", "regression", "spearman", "mL.min-1.g-1"),
    Endpoint("ames", "classification", "auroc", "class"),
    Endpoint("bbb_martins", "classification", "auroc", "class"),
    Endpoint("bioavailability_ma", "classification", "auroc", "class"),
    Endpoint("hia_hou", "classification", "auroc", "class"),
    Endpoint("pgp_broccatelli", "classification", "auroc", "class"),
    Endpoint("herg", "classification", "auroc", "class"),
    Endpoint("dili", "classification", "auroc", "class"),
    Endpoint("cyp3a4_substrate_carbonmangels", "classification", "auroc", "class"),
    Endpoint("cyp2c9_veith", "classification", "auprc", "class"),
    Endpoint("cyp2d6_veith", "classification", "auprc", "class"),
    Endpoint("cyp3a4_veith", "classification", "auprc", "class"),
    Endpoint("cyp2c9_substrate_carbonmangels", "classification", "auprc", "class"),
    Endpoint("cyp2d6_substrate_carbonmangels", "classification", "auprc", "class"),
)

ENDPOINTS: dict[str, Endpoint] = {endpoint.name: endpoint for endpoint in _ENDPOINTS}


def get(name: str) -> Endpoint:
    """Return the endpoint called `name`; raises KeyError listing the valid names."""
    try:
        return ENDPOINTS[name]
    except KeyError:
        raise KeyError(f"{name!r} is not a TDC ADMET dataset. Available: {', '.join(ENDPOINTS)}") from None
