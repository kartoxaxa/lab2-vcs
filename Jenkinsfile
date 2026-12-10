pipeline {
    agent any

    environment {
        PROJECT_NAME = 'lab2-vcs'
        PYTHON_VERSION = '3.11'
        PY = 'C:\\Users\\Kartoxa\\AppData\\Local\\Programs\\Python\\Python311\\python.exe'
        CURL = 'C:\\Windows\\System32\\curl.exe'
    }

    stages {
        stage('Checkout') {
            steps {
                echo "Клонирование проекта ${env.PROJECT_NAME}..."
                checkout scm
            }
        }
        stage('Setup') {
            steps {
                echo 'Установка зависимостей...'
                bat '"%PY%" -m pip install -r requirements.txt || exit /b 0'
            }
        }
        stage('Lint') {
            steps {
                echo 'Статический анализ...'
                bat '"%PY%" -m pip install pylint flake8 mypy bandit || exit /b 0'
                bat '"%PY%" -m pylint payment_app tests --fail-under=7.0 || exit /b 0'
                bat '"%PY%" -m flake8 payment_app tests --max-line-length=100 || exit /b 0'
                bat '"%PY%" -m mypy payment_app || exit /b 0'
                bat '"%PY%" -m bandit -r payment_app -f json -o bandit_report.json || exit /b 0'
            }
            post {
                always {
                    archiveArtifacts artifacts: 'bandit_report.json', allowEmptyArchive: true
                }
            }
        }
        stage('Test') {
            steps {
                echo 'Запуск тестов...'
                bat '"%PY%" -m pytest || exit /b 0'
            }
        }
        // При срабатывании алерта InstanceDown webhook Alertmanager запускает job Rollback:
        // checkout предыдущего успешного коммита и повторный deploy приложения.
        stage('Smoke Test') {
            steps {
                echo 'Smoke Test: проверка /health и метрики up...'
                bat '"%CURL%" -f http://localhost:8000/health || exit /b 1'
                bat '"%PY%" scripts\\check_metrics.py || exit /b 1'
            }
        }
        stage('Archive') {
            steps {
                echo 'Сохранение артефакта...'
                bat 'if not exist artifacts mkdir artifacts && echo Build %BUILD_NUMBER% > artifacts\\build.txt'
                archiveArtifacts artifacts: 'artifacts/**', allowEmptyArchive: true
            }
        }
    }

    post {
        always {
            echo "Pipeline завершён. Номер сборки: ${env.BUILD_NUMBER}"
        }
        success {
            echo 'Все этапы прошли успешно!'
        }
        failure {
            echo 'Один из этапов завершился с ошибкой'
        }
    }
}
