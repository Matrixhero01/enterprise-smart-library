pipeline {
    agent any

    options {
        timestamps()
    }

    environment {
        PYTHONUNBUFFERED = '1'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                echo 'Source code checked out successfully.'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Code Quality - Flake8') {
            steps {
                sh '''
                    .venv/bin/flake8 app database tests --max-line-length=100
                '''
            }
        }

        stage('Automated Tests') {
            steps {
                sh '''
                    mkdir -p reports

                    .venv/bin/python -m pytest -v \
                    --cov=app \
                    --cov-report=term-missing \
                    --cov-report=xml:reports/coverage.xml \
                    --junitxml=reports/test-results.xml \
                    tests/
                '''
            }
        }
    }

    post {
        always {
            junit testResults: 'reports/test-results.xml',
                  allowEmptyResults: true

            archiveArtifacts artifacts: 'reports/*',
                             allowEmptyArchive: true
        }

        success {
            echo 'CI Pipeline completed successfully!'
        }

        failure {
            echo 'CI Pipeline failed. Check the console output.'
        }
    }
}
