# Retrain report 20261214-121136

**Decision: PROMOTED** (rule: new macro-F1 >= production macro-F1 - 0.01)

Data: 3723 posts from 1 file(s), 36 tags with >= 20 posts; test set 779 posts.

| Model | Accuracy | Macro-F1 |
|---|---|---|
| New | 0.5725 | 0.5424 |
| Production | n/a (first model) | n/a (first model) |

## Files

- `stackoverflow_posts.csv`: 9999 rows

## Per-tag scores (new model)

| Tag | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| .net | 0.20 | 0.14 | 0.16 | 29 |
| algorithm | 0.60 | 0.60 | 0.60 | 5 |
| android | 0.83 | 0.62 | 0.71 | 16 |
| apache-flex | 0.88 | 0.64 | 0.74 | 11 |
| asp.net | 0.69 | 0.56 | 0.62 | 36 |
| asp.net-mvc | 0.31 | 0.44 | 0.36 | 9 |
| c | 0.29 | 0.33 | 0.31 | 15 |
| c# | 0.42 | 0.56 | 0.48 | 102 |
| c++ | 0.53 | 0.54 | 0.54 | 35 |
| cocoa | 0.67 | 0.29 | 0.40 | 7 |
| css | 0.50 | 0.60 | 0.55 | 5 |
| database | 0.14 | 0.25 | 0.18 | 4 |
| delphi | 1.00 | 0.20 | 0.33 | 5 |
| django | 0.85 | 0.92 | 0.88 | 12 |
| flash | 0.40 | 0.50 | 0.44 | 4 |
| git | 1.00 | 0.50 | 0.67 | 4 |
| html | 0.55 | 0.67 | 0.60 | 18 |
| iphone | 0.71 | 0.59 | 0.64 | 46 |
| java | 0.64 | 0.70 | 0.67 | 70 |
| javascript | 0.71 | 0.43 | 0.54 | 46 |
| jquery | 0.60 | 0.71 | 0.65 | 34 |
| mysql | 0.43 | 0.33 | 0.38 | 9 |
| objective-c | 0.00 | 0.00 | 0.00 | 5 |
| perl | 0.80 | 1.00 | 0.89 | 4 |
| php | 0.65 | 0.63 | 0.64 | 104 |
| python | 0.64 | 0.75 | 0.69 | 40 |
| ruby | 0.78 | 0.88 | 0.82 | 8 |
| ruby-on-rails | 0.92 | 0.73 | 0.81 | 15 |
| sql | 0.48 | 0.43 | 0.45 | 23 |
| sql-server | 0.25 | 0.20 | 0.22 | 10 |
| svn | 0.75 | 0.86 | 0.80 | 7 |
| vb.net | 0.33 | 0.29 | 0.31 | 7 |
| visual-studio | 0.40 | 0.50 | 0.44 | 4 |
| windows | 0.62 | 0.56 | 0.59 | 9 |
| wpf | 0.69 | 0.79 | 0.73 | 14 |
| xml | 0.80 | 0.57 | 0.67 | 7 |
