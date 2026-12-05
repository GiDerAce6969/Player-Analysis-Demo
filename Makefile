demo:
	python src/generate_data.py
	python src/code_feedback.py --method rules
	python src/analyze.py

clean:
	rm -f data/*.csv data/*.json reports/*.md reports/figures/*.png
