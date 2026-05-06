Create an autograder Python CLI application that, given a pytest test suite in an input folder, runs the tests against a given project folder. Each test will contribute to the total score of the assignment (by default, it should be 100 divided by the total number of tests). The default passing grade is 100. Once run, it should display a user-friendly summary of the passed tests and the current grade. The application needs to use uv. The application should be very minimalistic, easy to explore, and easy to understand. It should have an elegant, simple design that puts the focus on being understandable and easy to modify if needed. To demonstrate the app in action, you can also mock up a project folder, assignment_1, which will be a git repository, and a tests folder, tests_assignment_1, in which the tests cover the following:

- the project is a git repository
- main exists
- feature exists as a remote branch
- feature includes the tip of main
- main:file1.txt contains exactly three lines
- main does not contain file2.txt
- feature:file1.txt contains exactly six lines
- feature:file2.txt exists and contains the expected text
- main contains three incremental milestones for file1.txt
- feature contains two incremental milestones after branching

Ask me if you have any questions or design decisions I should make.