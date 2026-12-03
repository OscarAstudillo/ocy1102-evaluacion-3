pipeline {
    agent any
    stages {
        stage('Build') {
            steps {
                sh 'python3 -m py_compile hola.py'
            }
        }
        stage('Test') {
            steps {
                sh 'python3 -m unittest -v test_hola'
            }
        }
        stage('Deploy') {
            steps {
                sh 'mkdir -p despliegue && cp hola.py despliegue/ && python3 despliegue/hola.py'
                archiveArtifacts artifacts: 'despliegue/hola.py', fingerprint: true
            }
        }
    }
}
