# Based on fedora-repo-not-rawhide.ks from fedora-kickstarts (release branch,
# commit d93b2ac): https://forge.fedoraproject.org/releng/spin-kickstarts
#
# Differences from upstream:
# 1) The updates repository must not be named "updates": Anaconda reserves that
#    name and silently ignores "repo --name=updates".
#    https://weldr.io/lorax/livemedia-creator.html
# 2) The "repo" lines use literal values (45, x86_64) instead of $releasever and
#    $basearch. They must match --releasever in build-all.sh.

repo --name=fedora --metalink=https://mirrors.fedoraproject.org/metalink?repo=fedora-45&arch=x86_64
repo --name=fedora-updates --metalink=https://mirrors.fedoraproject.org/metalink?repo=updates-released-f45&arch=x86_64
#repo --name=fedora-updates-testing --metalink=https://mirrors.fedoraproject.org/metalink?repo=updates-testing-f45&arch=x86_64
url --metalink=https://mirrors.fedoraproject.org/metalink?repo=fedora-$releasever&arch=$basearch
