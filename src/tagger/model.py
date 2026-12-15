"""Model definition, scoring and prediction. Kept free of pandas so the API image stays small."""
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline, make_pipeline, make_union
from sklearn.svm import LinearSVC

# SVM has no probabilities and raw Naive Bayes ones are tiny; calibration makes one threshold fit all models.
MODELS = {
    "logistic_regression": LogisticRegression(C=10, max_iter=2000, class_weight="balanced"),
    "linear_svm": CalibratedClassifierCV(LinearSVC(C=0.5, class_weight="balanced"), cv=3),
    "naive_bayes": CalibratedClassifierCV(ComplementNB(alpha=0.3), cv=3),
}
DEFAULT_MODEL = "logistic_regression"


def build_pipeline(name: str) -> Pipeline:
    """TF-IDF word + char n-grams with one of the MODELS classifiers (see poc/data-science.ipynb)."""
    return make_pipeline(
        make_union(
            # keep '#' and '+' so c# / c++ don't collapse to c
            TfidfVectorizer(token_pattern=r"[\w#+]+", ngram_range=(1, 2), sublinear_tf=True),
            TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True),
        ),
        clone(MODELS[name]),
    )


def evaluate(model, titles, tags) -> dict:
    pred = model.predict(list(titles))
    report = classification_report(tags, pred, output_dict=True, zero_division=0)
    per_class = {k: {m: round(v[m], 4) for m in ("precision", "recall", "f1-score", "support")}
                 for k, v in report.items() if k not in ("accuracy", "macro avg", "weighted avg")}
    return {
        "accuracy": round(accuracy_score(tags, pred), 4),
        # Score over the test set's own labels, so a model missing a tag is penalised for it.
        "macro_f1": round(f1_score(tags, pred, average="macro", labels=sorted(set(tags)), zero_division=0), 4),
        "per_class": per_class,
    }


def top_k(model, titles: list[str], k: int = 3) -> list[list[tuple[str, float]]]:
    proba = model.predict_proba(titles)
    classes = model.classes_
    return [[(str(classes[i]), float(row[i])) for i in row.argsort()[::-1][:k]] for row in proba]
