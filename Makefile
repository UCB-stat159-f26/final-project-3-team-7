ENV_NAME = final-project-3-team-7
NB_EXEC = conda run -n $(ENV_NAME) jupyter nbconvert --to notebook --execute --inplace

.PHONY: env test all site clean

env:
	conda env update -n $(ENV_NAME) -f environment.yml --prune || conda env create -f environment.yml
	conda run -n $(ENV_NAME) python -m ipykernel install --user --name=$(ENV_NAME)
	conda run -n $(ENV_NAME) Rscript -e "IRkernel::installspec(user = TRUE)"

test:
	PYTHONPATH=src conda run -n $(ENV_NAME) pytest
	conda run -n $(ENV_NAME) Rscript -e "testthat::test_dir('tests/testthat')"

all:
	for nb in analysis-*/*.ipynb analysis-*/*/*.ipynb; do \
		case "$$nb" in *cleaning*|*clean*) [ -f "$$nb" ] && $(NB_EXEC) "$$nb" ;; esac; \
	done
	for nb in analysis-*/*.ipynb analysis-*/*/*.ipynb; do \
		case "$$nb" in *cleaning*|*clean*) ;; *) [ -f "$$nb" ] && $(NB_EXEC) "$$nb" ;; esac; \
	done
	[ -f main-report.ipynb ] && $(NB_EXEC) main-report.ipynb

site:
	conda run -n $(ENV_NAME) myst build --html

clean:
	rm -f analysis-*/data/clean-*.csv
	rm -f analysis-*/data/*_clean.parquet
	rm -f analysis-*/figures/*.png
	rm -rf _build
