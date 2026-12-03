import jenkins.model.Jenkins
import hudson.plugins.git.*
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition

def jenkins = Jenkins.get()
['EF10-Pipeline': 'Jenkinsfile', 'EF11-Seguridad': 'Jenkinsfile.ef11'].each { name, script ->
    if (jenkins.getItem(name) == null) {
        def remote = new UserRemoteConfig('file:///repo', null, null, null)
        def scm = new GitSCM([remote], [new BranchSpec('*/main')], false, [], null, null, [])
        def job = jenkins.createProject(WorkflowJob, name)
        def definition = new CpsScmFlowDefinition(scm, script)
        definition.setLightweight(false)
        job.definition = definition
        job.save()
        if (name == 'EF10-Pipeline') {
            job.scheduleBuild2(15)
        }
    }
}
