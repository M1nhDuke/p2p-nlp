# Retrain report 20261215-100745

Data: 3723 posts from 1 file(s), 36 tags with >= 20 posts; test set 779 posts.

A model is promoted if its new macro-F1 >= its production macro-F1 - 0.01.

| Model | Decision | New accuracy | New macro-F1 | Production accuracy | Production macro-F1 |
|---|---|---|---|---|---|
| logistic_regression | **PROMOTED** | 0.5725 | 0.5424 | n/a | n/a |
| linear_svm | **PROMOTED** | 0.5777 | 0.5450 | n/a | n/a |
| naive_bayes | **PROMOTED** | 0.5546 | 0.4889 | n/a | n/a |

## Files

- `stackoverflow_posts.csv`: 9999 rows

## Per-tag scores: logistic_regression (new model)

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

## Per-tag scores: linear_svm (new model)

| Tag | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| .net | 0.22 | 0.07 | 0.11 | 29 |
| algorithm | 0.75 | 0.60 | 0.67 | 5 |
| android | 1.00 | 0.56 | 0.72 | 16 |
| apache-flex | 0.88 | 0.64 | 0.74 | 11 |
| asp.net | 0.70 | 0.53 | 0.60 | 36 |
| asp.net-mvc | 0.31 | 0.44 | 0.36 | 9 |
| c | 0.42 | 0.33 | 0.37 | 15 |
| c# | 0.39 | 0.67 | 0.49 | 102 |
| c++ | 0.58 | 0.51 | 0.55 | 35 |
| cocoa | 0.00 | 0.00 | 0.00 | 7 |
| css | 0.38 | 0.60 | 0.46 | 5 |
| database | 0.33 | 0.25 | 0.29 | 4 |
| delphi | 0.75 | 0.60 | 0.67 | 5 |
| django | 0.85 | 0.92 | 0.88 | 12 |
| flash | 0.50 | 0.75 | 0.60 | 4 |
| git | 1.00 | 0.75 | 0.86 | 4 |
| html | 0.58 | 0.61 | 0.59 | 18 |
| iphone | 0.73 | 0.59 | 0.65 | 46 |
| java | 0.65 | 0.73 | 0.68 | 70 |
| javascript | 0.74 | 0.37 | 0.49 | 46 |
| jquery | 0.66 | 0.68 | 0.67 | 34 |
| mysql | 0.33 | 0.11 | 0.17 | 9 |
| objective-c | 0.00 | 0.00 | 0.00 | 5 |
| perl | 0.80 | 1.00 | 0.89 | 4 |
| php | 0.60 | 0.68 | 0.64 | 104 |
| python | 0.70 | 0.75 | 0.72 | 40 |
| ruby | 0.75 | 0.75 | 0.75 | 8 |
| ruby-on-rails | 1.00 | 0.73 | 0.85 | 15 |
| sql | 0.47 | 0.30 | 0.37 | 23 |
| sql-server | 0.33 | 0.30 | 0.32 | 10 |
| svn | 0.78 | 1.00 | 0.88 | 7 |
| vb.net | 0.40 | 0.29 | 0.33 | 7 |
| visual-studio | 0.40 | 0.50 | 0.44 | 4 |
| windows | 0.50 | 0.44 | 0.47 | 9 |
| wpf | 0.77 | 0.71 | 0.74 | 14 |
| xml | 0.67 | 0.57 | 0.62 | 7 |

## Per-tag scores: naive_bayes (new model)

| Tag | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| .net | 0.42 | 0.17 | 0.24 | 29 |
| algorithm | 0.67 | 0.40 | 0.50 | 5 |
| android | 1.00 | 0.38 | 0.55 | 16 |
| apache-flex | 0.88 | 0.64 | 0.74 | 11 |
| asp.net | 0.76 | 0.53 | 0.62 | 36 |
| asp.net-mvc | 0.40 | 0.22 | 0.29 | 9 |
| c | 0.17 | 0.07 | 0.10 | 15 |
| c# | 0.33 | 0.72 | 0.45 | 102 |
| c++ | 0.59 | 0.54 | 0.57 | 35 |
| cocoa | 0.00 | 0.00 | 0.00 | 7 |
| css | 0.38 | 0.60 | 0.46 | 5 |
| database | 0.50 | 0.25 | 0.33 | 4 |
| delphi | 1.00 | 0.60 | 0.75 | 5 |
| django | 0.83 | 0.83 | 0.83 | 12 |
| flash | 0.75 | 0.75 | 0.75 | 4 |
| git | 0.33 | 0.25 | 0.29 | 4 |
| html | 0.56 | 0.50 | 0.53 | 18 |
| iphone | 0.86 | 0.52 | 0.65 | 46 |
| java | 0.55 | 0.73 | 0.63 | 70 |
| javascript | 0.81 | 0.37 | 0.51 | 46 |
| jquery | 0.62 | 0.71 | 0.66 | 34 |
| mysql | 0.50 | 0.11 | 0.18 | 9 |
| objective-c | 0.00 | 0.00 | 0.00 | 5 |
| perl | 0.75 | 0.75 | 0.75 | 4 |
| php | 0.64 | 0.71 | 0.68 | 104 |
| python | 0.88 | 0.70 | 0.78 | 40 |
| ruby | 0.83 | 0.62 | 0.71 | 8 |
| ruby-on-rails | 0.86 | 0.80 | 0.83 | 15 |
| sql | 0.56 | 0.22 | 0.31 | 23 |
| sql-server | 0.30 | 0.30 | 0.30 | 10 |
| svn | 0.83 | 0.71 | 0.77 | 7 |
| vb.net | 0.29 | 0.29 | 0.29 | 7 |
| visual-studio | 0.40 | 0.50 | 0.44 | 4 |
| windows | 0.33 | 0.11 | 0.17 | 9 |
| wpf | 0.77 | 0.71 | 0.74 | 14 |
| xml | 0.50 | 0.14 | 0.22 | 7 |
