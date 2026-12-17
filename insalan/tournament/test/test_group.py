"""Tournament Group Module Tests"""

from datetime import date
from django.contrib.auth.hashers import make_password
from django.db.utils import IntegrityError

from rest_framework.test import APITestCase
from django.test import TestCase

from insalan.tournament.manage.group import generate_groups, create_group_matchs

from insalan.tournament.models import (
    Player,
    Team,
    EventTournament,
    Event,
    Game,
    Stage,
    Group,
    Seeding,
    GroupMatch,
    GroupTiebreakScore,
    BestofType,
    MatchStatus,
    PaymentStatus,
    Score
)
from insalan.user.models import User

class GroupEndpointTestCase(APITestCase):
    """Group Endpoint Unit Test Class"""

    def setUp(self) -> None:
        """Setup method for Unit Tests"""

        # Basic setup for a one-tournamnent game event
        event = Event.objects.create(
            name="InsaLan Test", date_start=date(2023,8,1), date_end=date(2023,8,2), description=""
        )
        game = Game.objects.create(name="Test Game")
        trnm = EventTournament.objects.create(game=game, event=event)
        team_one: Team = Team.objects.create(
            name="La Team Test",
            tournament=trnm,
            password=make_password("password"),
        )

        # Second edition
        event_two = Event.objects.create(
            name="InsaLan Test (Past)",
            date_start=date(2023,3,1),
            date_end=date(2023,3,2),
            description=""
        )
        trnm_two = EventTournament.objects.create(game=game, event=event_two)
        team_two: Team = Team.objects.create(
            name="La Team Test Passée", tournament=trnm_two, password=make_password("password2")
        )

        # Now the users

        User.objects.create_superuser(
            username="adminuser",
            email="admin.user.test@insalan.fr",
            password="^ThisIsAnAdminPassword42$",
            first_name="Iam",
            last_name="Staff",
        )

        user_one = User.objects.create_user(
            username="testplayer",
            email="player.user.test@insalan.fr",
            password="^ARandomPassword1$",
            first_name="Iam",
            last_name="Player",
        )

        User.objects.create_user(
            username="randomplayer",
            email="randomplayer@gmail.com",
            password="IUseAVerySecurePassword",
            first_name="Random",
            last_name="Player",
        )

        another_player = User.objects.create_user(
            username="anotherplayer",
            password="ThisIsPassword",
        )

        # Now, registrations
        Player.objects.create(team=team_one, user=user_one, name_in_game="playerOne")
        Player.objects.create(team=team_one, user=another_player, name_in_game="PlayerTwo")
        Player.objects.create(team=team_two, user=another_player, name_in_game="RandomKiller")

    def test_list_groups(self) -> None:
        """
        List groups from the API endpoint
        """
        # get /v1/tournament/group/
        raise NotImplementedError()

    def test_create_groups(self) -> None:
        """
        Add a list of groups from the API endpoint
        """
        # post /v1/tournament/group/{id}
        user = User.objects.get(username="adminuser")
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(
            event=event,
            name="Create Group Tournament",
            game=game
        )

        user_one = User.objects.get(username="testplayer")
        user_two = User.objects.get(username="randomplayer")

        team_one = Team.objects.create(tournament=trnm, name="team1", validated=True)
        team_two = Team.objects.create(tournament=trnm, name="team2", validated=True)
        Player.objects.create(user=user_one, team=team_one, payment_status=PaymentStatus.PAID)
        Player.objects.create(user=user_two, team=team_two, payment_status=PaymentStatus.PAID)

        data: object = {
            "tournament": trnm.pk,
            "name": "Created Group",
            "teams": [team_one.pk, team_two.pk],
            "seeding": [0, 0],
        }

        #check permission
        self.assertEqual(
            self.client.post("/v1/tournament/group/", data).status_code, 403)

        self.client.force_login(user=user)
        # delete request
        request = self.client.post(
            "/v1/tournament/group/", 
            data,
        )

        # check response
        self.assertEqual(request.status_code, 201)
        # issue here when calling super().update(instance, validated_data) from Serializer.update()
        data = [{
            "tournament": trnm.pk,
            "name": "Created Group 2",
        },
        {
            "tournament": trnm.pk,
            "name": "Created Group 3",
        }]

        request = self.client.post(
            "/v1/tournament/group/", 
            data,
        )

        # check response
        self.assertEqual(request.status_code, 201)
        # other issue because multiple values aren't supported

        # check data
        Group.objects.get(tournament=trnm, name="Created group")
        Group.objects.get(tournament=trnm, name="Created group 2")
        Group.objects.get(tournament=trnm, name="Created group 3")

    def test_group_details(self) -> None:
        """
        Get group details from the API endpoint
        """
        # get /v1/tournament/group/{id}
        raise NotImplementedError()

    def test_update_group_match(self) -> None:
        """
        Change information on a group match from the API
        """
        # patch /v1/tournament/group/{group_id}/match/{match_id}
        raise NotImplementedError()

    def test_delete_group_with_ongoing_match(self) -> None:
        """
        Try to delete group with ongoing matchs in it
        """
        # delete /v1/tournament/group/{id}
        user = User.objects.get(username="adminuser")
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(event=event, name="Delete Group", game=game)
        group = Group.objects.create(tournament=trnm)

        user_one = User.objects.get(username="testplayer")
        user_two = User.objects.get(username="randomplayer")

        team_one = Team.objects.create(tournament=trnm, name="team1", validated=True)
        team_two = Team.objects.create(tournament=trnm, name="team2", validated=True)
        Player.objects.create(user=user_one, team=team_one, payment_status=PaymentStatus.PAID)
        Player.objects.create(user=user_two, team=team_two, payment_status=PaymentStatus.PAID)

        match = GroupMatch.objects.create(
            round_number=1,
            index_in_round=1,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.ONGOING,
        )
        match.teams.set([team_one, team_two])

        self.client.force_login(user=user)
        # delete request
        request = self.client.delete(
            f"/v1/tournament/group/{group.pk}/",
            content_type="application/json",
        )

        # check response
        self.assertEqual(request.status_code, 400)
        self.assertIn("error", request.json())

        Group.objects.get(tournament=trnm)

    def test_delete_group(self) -> None:
        """
        Delete group from the API
        """
        # delete /v1/tournament/group/{id}
        user = User.objects.get(username="adminuser")
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(event=event, name="Delete Group", game=game)
        group = Group.objects.create(tournament=trnm)

        #check permission
        self.assertEqual(
            self.client.delete(f"/v1/tournament/group/{group.pk}/").status_code, 403)

        self.client.force_login(user=user)
        # delete request
        request = self.client.delete(
            f"/v1/tournament/group/{group.pk}/",
            content_type="application/json",
        )

        # check response
        self.assertEqual(request.status_code, 204)

        # check data
        self.assertRaises(Group.DoesNotExist, Group.objects.get, pk=group.pk)

    def test_create_group_match(self) -> None:
        """
        Create a match from the API endpoint
        """
        # post /v1/tournament/groups/matchs/create
        user = User.objects.get(username="adminuser")
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(
            event=event,
            name="Create Group Tournament",
            game=game
        )

        user_one = User.objects.get(username="testplayer")
        user_two = User.objects.get(username="randomplayer")
        group = Group.objects.create(tournament=trnm)

        team_one = Team.objects.create(tournament=trnm, name="team1", validated=True)
        team_two = Team.objects.create(tournament=trnm, name="team2", validated=True)
        Player.objects.create(user=user_one, team=team_one, payment_status=PaymentStatus.PAID)
        Player.objects.create(user=user_two, team=team_two, payment_status=PaymentStatus.PAID)
        Seeding.objects.create(group=group, team=team_one)
        Seeding.objects.create(group=group, team=team_two)

        data = {
            "groups": [group.pk],
            "bo_type": 1,
            "play_all": False,
            "round_count": 1,
        }

        #check permission
        self.assertEqual(
            self.client.post("/v1/tournament/groups/matchs/create/", data).status_code, 403)

        self.client.force_login(user=user)
        # delete request
        request = self.client.post(
            "/v1/tournament/groups/matchs/create/", 
            data,
        )

        # check response
        self.assertEqual(request.status_code, 201)

        # check data
        self.assertNotEqual(GroupMatch.objects.filter(group=group.pk).count(), 0)
        self.assertEqual(GroupMatch.objects.filter(group=group.pk).count(), 1)

    def test_launch_group_match(self) -> None:
        """
        Launch matchs from the API endpoint
        """
        # patch /v1/tournament/groups/matchs/launch
        raise NotImplementedError()

    def test_delete_group_match_ongoing(self) -> None:
        """
        Try to delete ongoing matchs from the API endpoint
        """
        # post /v1/tournament/groups/matchs/delete
        user = User.objects.get(username="adminuser")
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(event=event, name="Delete Group", game=game)
        group = Group.objects.create(tournament=trnm)

        match = GroupMatch.objects.create(
            round_number=1,
            index_in_round=1,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.SCHEDULED,
        )
        match_ongoing = GroupMatch.objects.create(
            round_number=2,
            index_in_round=1,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.ONGOING,
        )

        data = [group.pk]

        #check permission
        self.assertEqual(
            self.client.post(
                "/v1/tournament/groups/matchs/delete/", data, content_type="application/json",
            ).status_code, 403)

        # delete request
        self.client.force_login(user=user)

        request = self.client.post(
            "/v1/tournament/groups/matchs/delete/",
            data,
            content_type="application/json",
        )

        # check response
        self.assertEqual(request.status_code, 400)
        self.assertIn("error", request.json())

        GroupMatch.objects.get(pk=match.pk)
        GroupMatch.objects.get(pk=match_ongoing.pk)

    def test_delete_group_match(self) -> None:
        """
        Delete matchs from the API endpoint
        """
        # post /v1/tournament/groups/matchs/delete
        user = User.objects.get(username="adminuser")
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(event=event, name="Delete Group", game=game)
        group = Group.objects.create(tournament=trnm, name="Matchs deleted")
        group_two = Group.objects.create(tournament=trnm, name="Matchs not deleted")

        match = GroupMatch.objects.create(
            round_number=1,
            index_in_round=1,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.SCHEDULED,
        )

        match_two = GroupMatch.objects.create(
            round_number=1,
            index_in_round=1,
            group=group_two,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.SCHEDULED,
        )

        data = [group.pk]

        #check permission
        self.assertEqual(
            self.client.post(
                "/v1/tournament/groups/matchs/delete/", data, content_type="application/json",
            ).status_code, 403)

        # delete request
        self.client.force_login(user=user)

        request = self.client.post(
            "/v1/tournament/groups/matchs/delete/",
            data,
            content_type="application/json",
        )

        # check response
        self.assertEqual(request.status_code, 204)
        self.assertRaises(GroupMatch.DoesNotExist, GroupMatch.objects.get, pk=match.pk)
        GroupMatch.objects.get(pk=match_two.pk)

    def test_update_group_match_score_not_ongoing(self) -> None:
        """
        Try to update match score while said match is scheduled or already over
        """
        # patch /v1/tournament/group/{group_id}/match/{match_id}/score
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(
            event=event,
            name="Group tournament",
            game=game,
            max_team_thresholds = [16, 32, 64],
            is_announced=True
        )
        user_one = User.objects.get(username="testplayer")
        user_two = User.objects.get(username="randomplayer")
        group = Group.objects.create(tournament=trnm)

        team_one = Team.objects.create(tournament=trnm, name="team1", validated=True)
        team_two = Team.objects.create(tournament=trnm, name="team2", validated=True)
        Player.objects.create(user=user_one, team=team_one, payment_status=PaymentStatus.PAID)
        Player.objects.create(user=user_two, team=team_two, payment_status=PaymentStatus.PAID)
        Seeding.objects.create(group=group, team=team_one)
        Seeding.objects.create(group=group, team=team_two)
        GroupTiebreakScore.objects.create(group=group, team=team_one)
        GroupTiebreakScore.objects.create(group=group, team=team_two)


        match = GroupMatch.objects.create(
            round_number=1,
            index_in_round=1,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.SCHEDULED,
        )
        match_over = GroupMatch.objects.create(
            round_number=1,
            index_in_round=2,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.COMPLETED,
        )

        match.teams.set([team_one, team_two])
        match_over.teams.set([team_one, team_two])

        self.client.force_login(user_one)
        data = {
            "team1_score": 1,
            "team2_score": 2,
        }
        request = self.client.patch(
            f"/v1/tournament/group/{group.pk}/match/{match.pk}/score/", 
            data,
            content_type="application/json"
        )
        self.assertEqual(request.status_code, 400)
        request = self.client.patch(
            f"/v1/tournament/group/{group.pk}/match/{match_over.pk}/score/",
            data,
            content_type="application/json"
        )
        self.assertEqual(request.status_code, 400)

    def test_update_group_match_score(self) -> None:
        """
        Update group match score from the API endpoint
        """
        # patch /v1/tournament/group/{group_id}/match/{match_id}/score
        game = Game.objects.get(name="Test Game")

        event = Event.objects.get(name="InsaLan Test")
        trnm = EventTournament.objects.create(
            event=event,
            name="Group tournament",
            game=game,
            max_team_thresholds = [16, 32, 64],
            is_announced=True
        )
        user_one = User.objects.get(username="testplayer")
        user_two = User.objects.get(username="randomplayer")
        stg = Stage.objects.create(tournament=trnm)
        group = Group.objects.create(tournament=trnm, stage=stg)

        team_one = Team.objects.create(tournament=trnm, name="team1", validated=True)
        team_two = Team.objects.create(tournament=trnm, name="team2", validated=True)
        Player.objects.create(user=user_one, team=team_one, payment_status=PaymentStatus.PAID)
        Player.objects.create(user=user_two, team=team_two, payment_status=PaymentStatus.PAID)
        Seeding.objects.create(group=group, team=team_one)
        Seeding.objects.create(group=group, team=team_two)
        GroupTiebreakScore.objects.create(group=group, team=team_one)
        GroupTiebreakScore.objects.create(group=group, team=team_two)

        match = GroupMatch.objects.create(
            round_number=1,
            index_in_round=1,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.ONGOING,
        )
        Score.objects.create(match=match, score=0, team=team_one)
        Score.objects.create(match=match, score=0, team=team_two)
        match.teams.set([team_one, team_two])

        data = {
            "team1_score": 1,
            "team2_score": 2
        }

        #check permission
        self.assertEqual(
            self.client.patch(
                f"/v1/tournament/group/{group.id}/match/{match.id}/score/",
                data,
                content_type="application/json"
            ).status_code, 403)

        self.client.force_login(user_one)

        request = self.client.patch(
            f"/v1/tournament/group/{group.pk}/match/{match.pk}/score/", 
            data,
            content_type="application/json"
        )
        self.assertEqual(request.status_code, 200)
        Score.objects.get(match=match, score=1, team=team_one)
        Score.objects.get(match=match, score=2, team=team_two)

    def test_update_group_match_results(self) -> None:
        """
        Test the result API endpoint
        """
        # post /v1/tournament/group/{group_id}/match/{match_id}/result
        raise NotImplementedError()

    def test_update_group_match_results_no_processor(self) -> None:
        """
        Try to use the result API endpoint on a group with no game processor
        """
        # post /v1/tournament/group/{group_id}/match/{match_id}/result
        raise NotImplementedError()

class GroupTestCase(TestCase):
    """Group Unit Test Class"""

    def setUp(self) -> None:
        """Setup method for Unit Tests"""

        # Basic setup for a one-tournamnent game event
        event = Event.objects.create(
            name="InsaLan Test", date_start=date(2023,8,1), date_end=date(2023,8,2), description=""
        )
        game = Game.objects.create(name="Test Game")
        trnm = EventTournament.objects.create(
            name="Group Tournament",
            game=game,
            event=event,
            max_team_thresholds = [6]
        )
        stg = Stage.objects.create(name="Test Stage", tournament=trnm, index=1)
        group = Group.objects.create(name="Test Group", stage=stg, round_count=3, tournament=trnm)

        users = [
            User.objects.create_user(
                username= f"User {i}",
                email=f"randomplayer{i}@gmail.com",
                password="IUseAVerySecurePassword",
                first_name="Random",
                last_name=f"Player{i}",
            ) for i in range(6)
        ]

        teams = [
            Team.objects.create(
                name=f"La Team Test {i}",
                tournament=trnm,
                password=make_password("password"),
            ) for i in range(6)
        ]

        # Now, registrations
        for i in range(6):
            Player.objects.create(team=teams[i], user=users[i], name_in_game=f"Player {i}")
            #seeding 0 for team 4 and no seeding for team 5
            if i != 5:
                Seeding.objects.create(group=group, team=teams[i], seeding=4-i)
        #Player.objects.create(team=team_one, user=user_one, name_in_game="playerOne")
        #Player.objects.create(team=team_one, user=another_player, name_in_game="PlayerTwo")
        #Player.objects.create(team=team_two, user=another_player, name_in_game="RandomKiller")

    def test_two_group_same_name_same_tournament(self) -> None:
        """
        Try to create two groups with the same name in one tournament
        """
        group = Group.objects.get(name="Test Group")
        self.assertRaises(IntegrityError,
            Group.objects.create,
            name="Test Group",
            tournament=group.get_tournament(),
            round_count=2
        )

    def test_get_infos(self) -> None:
        """
        Get general infos on the match
        check tournament and match functions
        """
        # get_name, get_teams, get_teams_id, get_teams_seeding, get_teams_seeding_by_id
        # get_sorted_teams, get_tournament
        trnm = EventTournament.objects.get(name="Group Tournament")
        stg = Stage.objects.get(name="Test Stage")
        group = Group.objects.get(name="Test Group")
        self.assertEqual(group.get_tournament(), trnm)
        self.assertEqual(group.stage, stg)

        teams = [Team.objects.get(name=f"La Team Test {i}") for i in range(5)]
        seeded_teams = [t.pk for t in teams[-2::-1]] + [t.pk for t in teams[-1:]]
        self.assertEqual(list(group.get_teams()), teams)
        self.assertEqual(list(group.get_teams_id()), [t.pk for t in teams])
        self.assertEqual(list(group.get_sorted_teams()), seeded_teams)
        self.assertEqual(group.get_teams_seeding(), {teams[i]:4-i for i in range(5)})
        self.assertEqual(group.get_teams_seeding_by_id(), {teams[i].pk:4-i for i in range(5)})

    def test_get_round_infos(self) -> None:
        """
        Get round infos on the match
        """
        # get_round_count, get_leaderboad, GroupMatch.get_tournament
        # get_matchs, get_tiebreak
        raise NotImplementedError()

    def test_get_match_winner_not_complete(self) -> None:
        """
        Test that there is no winner returned when there is no single winner
        when calling from the manage script
        """
        raise NotImplementedError()

    def test_get_match_winner(self) -> None:
        """
        Get winner in a completed group match
        """
        raise NotImplementedError()

    def test_create_matchs(self) -> None:
        """
        Create group matchs with the manage script
        """
        group = Group.objects.get(name="Test Group")

        cleared_match = GroupMatch.objects.create(
            round_number=1,
            index_in_round=1,
            group=group,
            bo_type= BestofType.BO1,
            play_all=True,
            status=MatchStatus.ONGOING,
        )
        create_group_matchs(group, BestofType.BO1, False)
        self.assertRaises(GroupMatch.DoesNotExist, GroupMatch.objects.get, pk=cleared_match.pk)
        matchs = GroupMatch.objects.filter(group=group)
        teams = group.get_sorted_teams()
        self.assertEqual(len(matchs), 9)
        self.assertEqual(len(matchs.filter(round_number=1)), 3)
        for i in range(3):
            for j in range(3):
                self.assertEqual(matchs[3*i+j].index_in_round, j+1)
                self.assertEqual(matchs[3*i+j].round_number, i+1)


        self.assertCountEqual(
            list(matchs[0].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[0]]
        )
        self.assertCountEqual(
            list(matchs[1].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[1], teams[4]]
        )
        self.assertCountEqual(
            list(matchs[2].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[2], teams[3]]
        )

        self.assertCountEqual(
            list(matchs[3].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[0], teams[4]]
        )
        self.assertCountEqual(
            list(matchs[4].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[3]]
        )
        self.assertCountEqual(
            list(matchs[5].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[1], teams[2]]
        )

        self.assertCountEqual(
            list(matchs[6].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[0], teams[3]]
        )
        self.assertCountEqual(
            list(matchs[7].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[4], teams[2]]
        )
        self.assertCountEqual(
            list(matchs[8].get_teams().values_list('pk', flat=True).order_by("pk")),
            [teams[1]]
        )

    def test_create_matchs_game_processor(self) -> None:
        """
        Create group matchs with the manage script with a game processor
        """
        raise NotImplementedError()

    def test_generate_group_matchs_no_seeding(self) -> None:
        """
        Generate matchs with the manage script
        """
        event = Event.objects.create(
            name="Group Matches Test",
            date_start=date(2023,8,1),
            date_end=date(2023,8,2),
            description=""
        )
        game = Game.objects.create(name="Test Game")
        trnm = EventTournament.objects.create(
            name="Group Tournament",
            game=game,
            event=event,
            max_team_thresholds = [8]
        )
        # 2 empty teams to check how the program handle group generation with them
        stg = Stage.objects.create(name="Test Stage", tournament=trnm, index=1)

        users = [
            User.objects.get(username= f"User {i}") for i in range(6)
        ]

        teams = [
            Team.objects.create(
                name=f"La Team Test {i}",
                tournament=trnm,
                password=make_password("password"),
                seed=5-i
            ) for i in range(6)
        ]

        # Now, registrations
        for i in range(6):
            Player.objects.create(
                team=teams[i],
                user=users[i],
                name_in_game=f"Player {i}",
                payment_status=PaymentStatus.PAID
            )

        generate_groups(
            tournament=trnm,
            count=2,
            team_per_group=4,
            names=["Group 1", "Group 2"],
            use_seeding=False,
            stage=stg,
            round_count=3
        )

        groups = Group.objects.filter(tournament=trnm, stage=stg)
        self.assertEqual(len(groups), 2)
        self.assertEqual(len(groups.filter(round_count=3)), 2)
        self.assertEqual(groups[0].get_name(), "Group 1")
        self.assertEqual(groups[1].get_name(), "Group 2")

        seedings = Seeding.objects.filter(group__in=list(groups))

        self.assertEqual(len(seedings.filter(group=groups[0])), 3)
        self.assertEqual(len(seedings.filter(group=groups[1])), 3)
        self.assertCountEqual(
            list(seedings.filter(group=groups[0]).values_list("team", "seeding")),
            [(teams[2*i].pk, i+1) for i in range(3)]
        )
        self.assertCountEqual(
            list(seedings.filter(group=groups[1]).values_list("team", "seeding")),
            [(teams[1+2*i].pk, i+1) for i in range(3)]
        )

    def test_generate_group_matchs_seeding(self) -> None:
        """
        Generate matchs with the manage script with seeding
        """
        event = Event.objects.create(
            name="Group Matches Test",
            date_start=date(2023,8,1),
            date_end=date(2023,8,2),
            description=""
        )
        game = Game.objects.create(name="Test Game")
        trnm = EventTournament.objects.create(
            name="Group Tournament",
            game=game,
            event=event,
            max_team_thresholds = [8]
        )
        # 2 empty teams to check how the program handle group generation with them
        stg = Stage.objects.create(name="Test Stage", tournament=trnm, index=1)

        users = [
            User.objects.get(username= f"User {i}") for i in range(6)
        ]

        teams = [
            Team.objects.create(
                name=f"La Team Test {i}",
                tournament=trnm,
                password=make_password("password"),
                seed=5-i
            ) for i in range(6)
        ]
        ordered_teams = teams[-2::-1] + [teams[-1]]

        # Now, registrations
        for i in range(6):
            Player.objects.create(
                team=teams[i],
                user=users[i],
                name_in_game=f"Player {i}",
                payment_status=PaymentStatus.PAID
            )

        generate_groups(
            tournament=trnm,
            count=2,
            team_per_group=4,
            names=["Group 1", "Group 2"],
            use_seeding=True,
            stage=stg,
            round_count=3
        )

        groups = Group.objects.filter(tournament=trnm, stage=stg)
        self.assertEqual(len(groups), 2)
        self.assertEqual(len(groups.filter(round_count=3)), 2)
        self.assertEqual(groups[0].get_name(), "Group 1")
        self.assertEqual(groups[1].get_name(), "Group 2")

        seedings = Seeding.objects.filter(group__in=list(groups))

        self.assertEqual(len(seedings.filter(group=groups[0])), 3)
        self.assertEqual(len(seedings.filter(group=groups[1])), 3)
        self.assertCountEqual(
            list(seedings.filter(group=groups[0]).values_list("team", "seeding")),
            [(ordered_teams[2*i].pk, i+1) for i in range(3)]
        )
        self.assertCountEqual(
            list(seedings.filter(group=groups[1]).values_list("team", "seeding")),
            [(ordered_teams[12*i].pk, i+1) for i in range(3)]
        )
