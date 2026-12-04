resource "aws_iam_role" "lambda" {
  name = "EsgiAlM2LambdaCCartierTp3Exo1"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = "sts:AssumeRole"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    school    = "esgi"
    promotion = "al-m2"
    user      = "CCartier"
  }
}
