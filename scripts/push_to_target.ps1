Set-Location "C:\Users\HP\puzzle-game"
Write-Output "Branch: $(git rev-parse --abbrev-ref HEAD)"
Write-Output "Remotes before:"
git remote -v

# Add target remote
git remote remove target 2>$null
git remote add target https://github.com/Harisbalaji5/Puzzle.git
Write-Output "Remotes after:"
git remote -v

# Stage and commit
git add -A
$commit = git commit -m "Apply UI polish and fix movement logic" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Output "Commit succeeded"
    Write-Output $commit
} else {
    Write-Output "Commit may have failed or nothing to commit"
    Write-Output $commit
}

# Push to target main
Write-Output "Pushing to target main..."
git push target HEAD:main
