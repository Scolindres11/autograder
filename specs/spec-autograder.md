# Spec: Autograder

## Behaviors
- The tool receives a GitHub repository URL as input
- It checks if the repository is a git repository
- It checks if the main branch exists
- It checks if the feature branch exists in the remote
- It checks if file1.txt exists in main
- It reports pass or fail for each condition

## Constraints
- Use Python
- Use UV for dependency management
- Use pytest for testing
- Keep the code simple and modular

## Out of scope
- Private repositories
- Authentication
