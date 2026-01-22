#/bin/bash
rm -f output/Draft_Form_1040.pdf
curl -X POST http://127.0.0.1:8000/generate-draft-1040 \
-H "Content-Type: application/json" \
-d '{
	"w2_wages": 135000,
	"taxable_income": 101200,
	"federal_withheld": 22000
}' \
--output Draft_Form_1040.pdf
open output/Draft_Form_1040.pdf