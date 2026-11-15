"""PrivateTournament Module Tests"""

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone, dateparse

from insalan.tournament.models import (
    PrivateTournament,
    Game,
    Team,
    Player,
    Group,
)
from insalan.user.models import User


class PrivateTournamentTestCase(TestCase):
    """
        This class tests the PrivateTournament class and its methods.
        It verifies that the class can be created, that it has the correct
        attributes, and that it can be saved to the database.

        For fields that are related to BaseTournament, see the
        BaseTournamentTestCase class.
    """

    def setUp(self) -> None:
        """Set up the Tournaments"""
        game_one = Game.objects.create(name="Test Game One")
        game_two = Game.objects.create(name="Test Game Two")
        game_three = Game.objects.create(name="Test Game Three")
        PrivateTournament.objects.create(name="Tourney 1", game=game_one, start=timezone.now())
        PrivateTournament.objects.create(name="Tourney 2", game=game_two, start=timezone.now())
        PrivateTournament.objects.create(name="Tourney 3", game=game_three, start=timezone.now())
        PrivateTournament.objects.create(name="Tourney 4", game=game_three, start=timezone.now())

    def test_list_private_tournaments(self) -> None:
        """Check the private tournament list API"""
        # get /v1/tournament/tournament/privates
        game = Game.objects.create(name="Test Game")
        tournament = PrivateTournament.objects.create(name="Test tournament", game=game)
        request_data = self.client.get("/v1/tournament/tournament/privates/", format="json").json()
        self.assertEqual(request_data[0]["name"], "Tourney 1")
        self.assertEqual(request_data[1]["name"], "Tourney 2")
        self.assertEqual(request_data[2]["name"], "Tourney 3")
        self.assertEqual(request_data[3]["name"], "Tourney 4")
        self.assertEqual(request_data[4]["name"], "Test tournament")
        self.assertEqual(request_data[4]["id"], tournament.pk)

    def test_private_tournament_details(self) -> None:
        """Check the private tournament details"""
        # get /v1/tournament/tournament/privates/{id}
        date = timezone.now()
        game = Game.objects.create(name="Test game")
        tournament = PrivateTournament.objects.create(
            name="Tournament details",
            game=game,
            password="secret",
            running=True,
            start=date,
            rewards="A reward",
            max_team_thresholds=[2, 8],
            description = "A description",
            rules="The rules"
        )
        team_one = Team.objects.create(
            name="First team",
            tournament=tournament
        )
        team_two = Team.objects.create(
            name="Second team",
            tournament=tournament
        )
        user_one = User.objects.create_user(
            username="testplayer",
            email="player.user.test@insalan.fr",
            password="^ThisIsAnAdminPassword42$",
            first_name="Iam",
            last_name="Staff",
        )
        user_two = User.objects.create_user(
            username="anotherplayer",
            password="ThisIsPassword",
        )

        Player.objects.create(team=team_one, user=user_one, name_in_game="playerOne")
        Player.objects.create(team=team_two, user=user_two, name_in_game="PlayerTwo")
        tournament.validate_eligible_teams()

        grp = Group.objects.create(tournament=tournament)

        request_data = self.client.get(
            f"/v1/tournament/tournament/privates/{tournament.pk}/"
        ).json()
        self.assertEqual(request_data["validated_teams"], 2)
        self.assertEqual(request_data["teams"][0]["id"], team_one.pk)
        self.assertEqual(request_data["teams"][1]["id"], team_two.pk)
        self.assertEqual(request_data["groups"][0]["id"], grp.pk)
        self.assertEqual(request_data["max_team_thresholds"][0], 2)
        self.assertEqual(request_data["max_team_thresholds"][1], 8)
        self.assertEqual(request_data["current_threshold_index"], 0)
        self.assertEqual(request_data["rewards"], "A reward")
        self.assertEqual(request_data["description"], "A description")
        self.assertEqual(request_data["rules"], "The rules")
        self.assertEqual(dateparse.parse_datetime(request_data["start"]), date)
        self.assertTrue(request_data["running"])

    def test_create_private_tournament(self) -> None:
        """Test creation of PrivateTournament"""
        game = Game.objects.create(name="New Game")
        tournament = PrivateTournament.objects.create(
            name="New Private Tournament",
            game=game,
            password="secret",
            running=True,
            start=timezone.now(),
            rewards="First place gets a trophy"
        )
        self.assertEqual(tournament.name, "New Private Tournament")
        self.assertEqual(tournament.password, "secret")
        self.assertTrue(tournament.running)
        self.assertEqual(tournament.rewards, "First place gets a trophy")

    def test_password_min_length(self) -> None:
        """Test that password must be at least 3 characters"""
        game = Game.objects.create(name="New Game")
        tournament = PrivateTournament(
            name="New Private Tournament",
            game=game,
            password="ab",
            running=True,
            start=timezone.now(),
            max_team_thresholds=[3],
            rewards="First place gets a trophy"
        )
        self.assertRaises(ValidationError, tournament.full_clean)

    def test_start_default(self) -> None:
        """Test that start date defaults to now"""
        game = Game.objects.create(name="New Game")
        tournament = PrivateTournament.objects.create(
            name="New Private Tournament",
            game=game,
            password="secret",
            running=True,
            rewards="First place gets a trophy"
        )
        self.assertIsNotNone(tournament.start)

    def test_rewards_blank(self) -> None:
        """Test that rewards can be blank"""
        game = Game.objects.create(name="New Game")
        tournament = PrivateTournament.objects.create(
            name="New Private Tournament",
            game=game,
            password="secret",
            running=True,
            start=timezone.now(),
            rewards=""
        )
        self.assertEqual(tournament.rewards, "")

    def test_running_default(self) -> None:
        """Test that running defaults to True"""
        game = Game.objects.create(name="New Game")
        tournament = PrivateTournament.objects.create(
            name="New Private Tournament",
            game=game,
            password="secret",
            start=timezone.now(),
            rewards="First place gets a trophy"
        )
        self.assertTrue(tournament.running)

    def test_team_validation(self) -> None:
        """Test that teams are validated as long as they're full"""
        # use basetournament.team_meet_validation_criteria and team.validated
        game = Game.objects.create(name="New Game", players_per_team=2)
        tournament = PrivateTournament.objects.create(
            name="New Private Tournament",
            game=game,
            password="secret",
            running=True,
            max_team_thresholds=[3],
        )
        team = Team.objects.create(
            name="My team",
            tournament=tournament
        )
        user_one = User.objects.create_user(
            username="testplayer",
            email="player.user.test@insalan.fr",
            password="^ThisIsAnAdminPassword42$",
            first_name="Iam",
            last_name="Staff",
        )
        user_two = User.objects.create_user(
            username="anotherplayer",
            password="ThisIsPassword",
        )

        Player.objects.create(team=team, user=user_one, name_in_game="playerOne")
        Player.objects.create(team=team, user=user_two, name_in_game="PlayerTwo")
        self.assertTrue(tournament.team_meets_validation_criteria(team))
        tournament.validate_eligible_teams()
        self.assertTrue(team.validated)
