import unittest
from unittest.mock import MagicMock, patch
from crewai import Agent, Task, Crew, Process
from skills.crewai_orchestrator.crew_orchestrator import CrewAIOrchestrator

class TestCrewAIOrchestrator(unittest.TestCase):

    def setUp(self):
        self.orchestrator = CrewAIOrchestrator()

    def test_create_agent(self):
        agent = self.orchestrator.create_agent(
            role='Test Role',
            goal='Test Goal',
            backstory='Test Backstory'
        )
        self.assertIsInstance(agent, Agent)
        self.assertEqual(agent.role, 'Test Role')
        self.assertEqual(agent.goal, 'Test Goal')
        self.assertEqual(agent.backstory, 'Test Backstory')

    def test_create_task(self):
        mock_agent = MagicMock(spec=Agent)
        task = self.orchestrator.create_task(
            description='Test Description',
            agent=mock_agent,
            expected_output='Test Output'
        )
        self.assertIsInstance(task, Task)
        self.assertEqual(task.description, 'Test Description')
        self.assertEqual(task.agent, mock_agent)
        self.assertEqual(task.expected_output, 'Test Output')

    @patch('skills.crewai_orchestrator.crew_orchestrator.Crew.kickoff')
    def test_run_crew_success(self, mock_kickoff):
        mock_kickoff.return_value = "Mission accomplished!"

        agent1 = self.orchestrator.create_agent(role='R1', goal='G1', backstory='B1')
        agent2 = self.orchestrator.create_agent(role='R2', goal='G2', backstory='B2')
        task1 = self.orchestrator.create_task(description='T1', agent=agent1)
        task2 = self.orchestrator.create_task(description='T2', agent=agent2)

        result = self.orchestrator.run_crew(agents=[agent1, agent2], tasks=[task1, task2])

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["output"], "Mission accomplished!")
        mock_kickoff.assert_called_once()

    @patch('skills.crewai_orchestrator.crew_orchestrator.Crew.kickoff')
    def test_run_crew_failure(self, mock_kickoff):
        mock_kickoff.side_effect = Exception("Crew failed")

        agent1 = self.orchestrator.create_agent(role='R1', goal='G1', backstory='B1')
        task1 = self.orchestrator.create_task(description='T1', agent=agent1)

        result = self.orchestrator.run_crew(agents=[agent1], tasks=[task1])

        self.assertEqual(result["status"], "error")
        self.assertIn("Crew failed", result["message"])
        mock_kickoff.assert_called_once()

if __name__ == '__main__':
    unittest.main()
