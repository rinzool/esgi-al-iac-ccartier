resource "aws_lambda_function" "lambda" {
  function_name = "EsgiAlM2CCartierTp3Exo1"
  role          = aws_iam_role.lambda.arn
  handler       = "app.handler"
  runtime       = "python3.13"
  filename      = "app.zip"

  tags = {
    school    = "esgi"
    promotion = "al-m2"
    user      = "CCartier"
  }
}
