// LEGACY / EXAMPLE ONLY — DO NOT RUN AS-IS. DO NOT CLAIM JENKINS CI/CD.
//
// This file is retained only as a pipeline example. It is NOT configured on
// any Jenkins server for this project, has NOT been run for this deployment,
// and must not be cited as Jenkins CI/CD. The live deployment
// (https://realestimate.vercel.app) is Vercel Git-based auto-deploy, not Jenkins.
//
// The previous version cloned another owner's repository, pushed to another
// owner's DockerHub account, and had a fake "Run Tests" stage that only echoed
// a message. Those references have been removed. If Jenkins is ever adopted,
// rewrite/verify every stage (agent tooling, credentials, registry, deploy
// target) against this repository first and record a real run before claiming it.
pipeline {
    agent any

    environment {
        IMAGE_NAME = 'realestimate:local'
    }

    stages {
        stage('Checkout') {
            steps {
                // Uses the repository this Jenkinsfile is committed to;
                // no hardcoded third-party repository.
                checkout scm
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -r requirements-dev.txt
                    .venv/bin/python -m unittest discover -s tests -v
                '''
            }
        }

        stage('Build Docker Image (local only)') {
            steps {
                // Local build only: no registry push and no deploy stage.
                sh 'docker build -t $IMAGE_NAME .'
            }
        }
    }
}
