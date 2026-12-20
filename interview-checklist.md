# Your interview checklist

## Your notes

**1. Walk me through your architecture. Why this many parts?**

The project is divided into different parts, and each part handles a different task. One part takes the user's question, another checks whether the request is allowed, and the AI handles the actual conversation. I kept everything separate so that the project is easier to understand, manage and make changes to.

**2. How do you know the AI's answer is right?**

The system checks the company handbook before answering questions, so the answers are based on actual company rules rather than just what the AI thinks. It also checks that the rules mentioned in the answer are real. I added two test cases for receipts, one normal and one containing hidden instructions. Both behaved as expected, and all 14 tests passed.

**3. What is the agent not allowed to do, and how is that enforced?**

The agent cannot see another employee's expense details. It automatically knows which employee is making the request, so the AI cannot simply choose someone else's ID to access their information. If an employee tries to access another person's claims, the request is blocked before the AI even processes it.

The AI is also not allowed to make the final decision about expense approvals. The system checks the company's rules and either approves the claim, rejects it or sends it to a manager.

In Module 5, I worked on making sure manager approval links are safe to use. If someone changes a link, uses an expired link or tries to change a decision that has already been made, the system rejects it.

**4. What happens when the model's API fails or limits you?**

If the AI service does not respond, the system tries again instead of immediately stopping. It makes three attempts with a small wait between them. If it still does not work, it shows an error message instead of crashing the application.

**5. What data goes to the model, and should it?**

The project uses fictional company and employee details instead of real personal or financial information. This helps protect employee privacy. The secret keys needed to connect to the AI are also stored separately and are not uploaded to GitHub. The system also identifies the employee from their request rather than trusting the ID written in their message.

**6. Which data structure or algorithm does your system rely on, and why?**

In Module 2, I worked on a search system that finds information from the company handbook based on what the user is asking, even if they use different words. This helps the AI find the correct company rules before answering.

In Module 4, I added a way to identify duplicate expense claims. The system compares the vendor and expense date with earlier claims, so the same expense cannot be submitted again under slightly different vendor names.

In Module 5, I worked on securing manager approval links. The system checks whether a link is genuine and still valid. I also made sure that once a manager approves or rejects a claim, their decision cannot be changed by someone clicking the link again.

**7. What does one answer cost, and how slow is it?**

In my testing, the AI usually took a few seconds to generate an answer. I also checked how much information was used and how long the responses took during testing. The estimated cost for the complete evaluation was very small. However, I could not verify the final cost because the connection to the tracking service failed.

**8. What did you build, and how did you work?**

In Module 5, I worked on the manager approval process. I created the parts that generate approval links, check whether they are valid and make sure that only the manager's first decision is accepted.

In Module 6, I added two receipt tests. One used a normal receipt, which was automatically approved. The other contained hidden instructions, so the system correctly sent it to a manager for review. All 14 tests passed successfully.

I followed the G.U.I.D.E. classroom workflow and used Kiro as my AI pair programmer. Kiro helped me understand the requirements, prepare plans, write the code and run the tests. I reviewed the suggestions and approved the steps before moving forward. It also helped maintain records of the work, decisions and commits. All the development records are available in the `guide-docs/` and `guide-history/` folders.