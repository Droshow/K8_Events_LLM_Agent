# Security group for RDS
resource "aws_security_group" "rds" {
  count = var.database_type == "postgresql" ? 1 : 0
  
  name_prefix = "${var.cluster_name}-rds-"
  vpc_id      = module.vpc.vpc_id

  ingress {
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
    description = "PostgreSQL from VPC"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.cluster_name}-rds-sg"
  }
}

# RDS PostgreSQL (only if database_type is postgresql)
resource "aws_db_subnet_group" "postgres" {
  count = var.database_type == "postgresql" ? 1 : 0
  
  name       = "${var.cluster_name}-db-subnet"
  subnet_ids = module.vpc.database_subnets

  tags = {
    Name = "${var.cluster_name}-db-subnet-group"
  }
}

resource "random_password" "db_password" {
  count   = var.database_type == "postgresql" ? 1 : 0
  length  = 16
  special = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

resource "aws_db_instance" "postgres" {
  count = var.database_type == "postgresql" ? 1 : 0
  
  identifier = "${var.cluster_name}-postgres"

  engine         = "postgres"
  engine_version = "16"
  instance_class = var.db_instance_class

  allocated_storage     = var.db_allocated_storage
  max_allocated_storage = var.db_allocated_storage * 2

  db_name  = "k8s_events"
  username = "k8sevents"
  password = random_password.db_password[0].result

  db_subnet_group_name   = aws_db_subnet_group.postgres[0].name
  vpc_security_group_ids = [aws_security_group.rds[0].id]

  publicly_accessible = false
  skip_final_snapshot = true  # For demo purposes

  backup_retention_period = 1
  backup_window          = "03:00-04:00"
  maintenance_window     = "mon:04:00-mon:05:00"

  enabled_cloudwatch_logs_exports = ["postgresql", "upgrade"]

  tags = {
    Name = "${var.cluster_name}-postgres"
  }
}

# Store DB credentials in AWS Secrets Manager
resource "aws_secretsmanager_secret" "db_credentials" {
  count = var.database_type == "postgresql" ? 1 : 0
  
  name = "${var.cluster_name}-db-credentials-v2"
  
  tags = {
    Name = "${var.cluster_name}-db-credentials-v2"
  }
}

resource "aws_secretsmanager_secret_version" "db_credentials" {
  count = var.database_type == "postgresql" ? 1 : 0
  
  secret_id = aws_secretsmanager_secret.db_credentials[0].id
  secret_string = jsonencode({
    username = aws_db_instance.postgres[0].username
    password = random_password.db_password[0].result
    host     = aws_db_instance.postgres[0].endpoint
    port     = aws_db_instance.postgres[0].port
    database = aws_db_instance.postgres[0].db_name
  })
}
