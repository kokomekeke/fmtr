pipeline {
    agent any

    environment {
        REPOSITORY_NAME = 'fmeter'
        PYTHON_MODULE_NAME = 'fmeter'
        PYTHON_PATH = '/usr/bin/python3.6'
        VIRTUAL_ENVIRONMENT_NAME = 'env'
        PYPI_EXTRA_INDEX_URL = 'https://pypi.cherubits.hu'
        PYPI_REPOSITORY = 'local'
    }

    stages {
        stage('SCM') {
            steps {
                slackSend channel: "#jenkins", message: "Build #${env.BUILD_NUMBER} Started - ${env.JOB_NAME} (<${env.BUILD_URL}|Open>)"
                git(url: "git@github.com:lordoftheflies/${REPOSITORY_NAME}.git", branch: 'master', changelog: true, credentialsId: 'credentials-github-lordoftheflies-ssh', poll: true)
            }
        }

        stage('Install virtual environment') {
            steps {
                sh '''if [ ! -d "${VIRTUAL_ENVIRONMENT_NAME}" ]; then
                    virtualenv --no-site-packages -p ${PYTHON_PATH} ${VIRTUAL_ENVIRONMENT_NAME}
                fi'''
            }
        }



        stage('Setup') {
            steps {
                sh '''. ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                    pip install -r requirements.txt --extra-index-url=${PYPI_EXTRA_INDEX_URL}
                    pip install -r requirements-dev.txt --extra-index-url=${PYPI_EXTRA_INDEX_URL}
                deactivate'''
            }
        }

        stage('Cleanup') {
            steps {
                sh '''. ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                    if [ -d "dist" ]; then
                        rm -r dist
                    fi
                deactivate'''
            }
        }

        stage('Test') {
            steps {
                script {
                    try {
                        sh '''. ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                            pytest --verbose --junit-xml testresults.xml
                        deactivate'''
                    } catch(error) {
                        echo 'Tests failed.'
                    }
                }
            }
            post {
                always {
                    // Archive unit tests for the future
                    junit allowEmptyResults: true, testResults: 'testresults.xml'
                }
            }
        }

        stage('Static code metrics') {
            steps {
                script {
                    try {
                        echo "Code Coverage"
                        sh  ''' . ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                                coverage run -m pytest --verbose --junit-xml testresults.xml
                                python -m coverage xml -i -o ./coverage.xml
                            '''
                        echo "PEP8 style check"
                        sh  ''' . ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                                pylint --disable=C ${PYTHON_MODULE_NAME} || true
                            '''
                    } catch(error) {
                        echo 'Tests failed.'
                    }
                }
            }

            post{
                always{
                    step([$class: 'CoberturaPublisher',
                                   autoUpdateHealth: false,
                                   autoUpdateStability: false,
                                   coberturaReportFile: 'coverage.xml',
                                   failNoReports: false,
                                   failUnhealthy: false,
                                   failUnstable: false,
                                   maxNumberOfBuilds: 10,
                                   onlyStable: false,
                                   sourceEncoding: 'ASCII',
                                   zoomCoverageChart: false])
                }
            }
        }

        stage('Update version') {
            when {
                branch "master"
                expression {
                    currentBuild.result == null || currentBuild.result == 'SUCCESS'
                }
            }
            steps {
                sh '''. ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                    BUMPED_VERSION=$(cat ${PYTHON_MODULE_NAME}/version.py | grep "__version__ = " | sed 's/__version__ =//' | tr -d "'")
                    echo "$BUMPED_VERSION"
                    bumpversion --allow-dirty --message 'Jenkins Build {$BUILD_NUMBER} bump version of {$REPOSITORY_NAME}: {current_version} -> {new_version}' --commit --tag --tag-name 'v{new_version}' --current-version $BUMPED_VERSION patch ${PYTHON_MODULE_NAME}/version.py
                deactivate'''

                sh '''git push origin master'''
            }
        }

        stage('Build') {
            when {
                expression {
                    currentBuild.result == null || currentBuild.result == 'SUCCESS'
                }
            }
            steps {
                sh '''. ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                    python setup.py sdist develop
                deactivate'''
            }
        }

        stage('Deploy staging') {
            when {
                expression {
                    currentBuild.result == null || currentBuild.result == 'SUCCESS'
                }
            }
            steps {
                sh '''. ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                    python setup.py sdist install
                deactivate'''
            }
        }

        stage('Distribute') {
            when {
                branch "master"
                expression {
                    currentBuild.result == null || currentBuild.result == 'SUCCESS'
                }
            }
            steps {
                script {
                    try {
                        sh '''. ./${VIRTUAL_ENVIRONMENT_NAME}/bin/activate
                            twine upload -r ${PYPI_REPOSITORY} dist
                        deactivate'''
                    } catch(error) {
                        echo 'Deploy failed.'
                    }

                    slackSend color: "warning", channel: "#jenkins", message: "Build #${env.BUILD_NUMBER} Deployment Completed - ${env.JOB_NAME} (<https://jenkins.cherubits.hu/blue/organizations/jenkins/${REPOSITORY_NAME}/detail/master/${env.BUILD_NUMBER}/pipeline|Open>, <https://pypi.cherubits.hu/packages/|Show>)"
                }
            }
        }

    }

    post {
        success {
            slackSend color: "good", channel: "#jenkins", message: "Build #${env.BUILD_NUMBER} Succeed - ${env.JOB_NAME} (<https://jenkins.cherubits.hu/blue/organizations/jenkins/${REPOSITORY_NAME}/detail/master/${env.BUILD_NUMBER}/pipeline|Open>)"
        }

        failure {
            slackSend color: "danger", channel: "#jenkins", message: "Build #${env.BUILD_NUMBER} Failed - ${env.JOB_NAME} (<https://jenkins.cherubits.hu/blue/organizations/jenkins/${REPOSITORY_NAME}/detail/master/${env.BUILD_NUMBER}/pipeline|Open>)"
        }
    }
}