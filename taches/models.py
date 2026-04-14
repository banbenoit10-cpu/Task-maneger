from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


PRIORITE_CHOICES = [
    ('basse', 'Basse'),
    ('moyenne', 'Moyenne'),
    ('haute', 'Haute'),
]

STATUT_CHOICES = [
    ('a_faire', 'À faire'),
    ('en_cours', 'En cours'),
    ('terminee', 'Terminée'),
]


class Tache(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    date_creation = models.DateTimeField(auto_now_add=True)
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    priorite = models.CharField(max_length=10, choices=PRIORITE_CHOICES, default='moyenne')
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='a_faire')
    emoji = models.CharField(max_length=4, blank=True, default='')
    deadline = models.DateTimeField(null=True, blank=True)
    date_completion = models.DateTimeField(null=True, blank=True)
    date_debut_travail = models.DateTimeField(null=True, blank=True)
    temps_travail_cumule = models.IntegerField(default=0, help_text='Temps de travail cumulé en secondes')

    def __str__(self):
        return f"{self.emoji} {self.titre}"

    @property
    def est_urgente(self):
        """La tâche est urgente si la deadline est dans moins de 24h."""
        if not self.deadline or self.statut == 'terminee':
            return False
        delta = self.deadline - timezone.now()
        return delta.total_seconds() > 0 and delta.total_seconds() < 86400

    @property
    def est_en_retard(self):
        """La tâche est en retard si la deadline est dépassée."""
        if not self.deadline or self.statut == 'terminee':
            return False
        return timezone.now() > self.deadline

    @property
    def xp_value(self):
        """Points XP gagnés en complétant cette tâche."""
        base = {'basse': 10, 'moyenne': 25, 'haute': 50}
        return base.get(self.priorite, 25)


class ProfilUtilisateur(models.Model):
    """Profil étendu avec gamification."""
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    xp_total = models.IntegerField(default=0)
    taches_terminees = models.IntegerField(default=0)
    streak_jours = models.IntegerField(default=0)
    derniere_completion = models.DateField(null=True, blank=True)

    @property
    def niveau(self):
        if self.xp_total < 100:
            return 1
        elif self.xp_total < 300:
            return 2
        elif self.xp_total < 600:
            return 3
        elif self.xp_total < 1000:
            return 4
        elif self.xp_total < 1500:
            return 5
        else:
            return 6

    @property
    def titre_niveau(self):
        titres = {
            1: 'Débutant',
            2: 'Apprenti',
            3: 'Productif',
            4: 'Expert',
            5: 'Maître',
            6: 'Légende',
        }
        return titres.get(self.niveau, 'Débutant')

    @property
    def xp_niveau_actuel(self):
        seuils = [0, 100, 300, 600, 1000, 1500, 9999]
        return seuils[self.niveau - 1]

    @property
    def xp_niveau_suivant(self):
        seuils = [0, 100, 300, 600, 1000, 1500, 9999]
        if self.niveau >= 6:
            return 9999
        return seuils[self.niveau]

    @property
    def xp_progression(self):
        """Pourcentage de progression vers le niveau suivant."""
        if self.niveau >= 6:
            return 100
        xp_dans_niveau = self.xp_total - self.xp_niveau_actuel
        xp_requis = self.xp_niveau_suivant - self.xp_niveau_actuel
        return int((xp_dans_niveau / xp_requis) * 100) if xp_requis > 0 else 100

    def ajouter_xp(self, points):
        self.xp_total += points
        self.taches_terminees += 1
        today = timezone.now().date()
        if self.derniere_completion:
            delta = (today - self.derniere_completion).days
            if delta == 1:
                self.streak_jours += 1
            elif delta > 1:
                self.streak_jours = 1
        else:
            self.streak_jours = 1
        self.derniere_completion = today
        self.save()

    def __str__(self):
        return f"Profil de {self.utilisateur.username} — Niv.{self.niveau}"

