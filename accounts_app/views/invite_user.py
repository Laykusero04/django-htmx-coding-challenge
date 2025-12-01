from django.shortcuts import render
from django.http import HttpResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from accounts_app.forms import InviteUserForm
from accounts_app.models import UserInvitation


class InviteUserView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        # This would be the view where the invited user can join.
        # Here we have to check if the provided token points to an invitation which is valid and not expired.
        ...

    def post(self, request, *args, **kwargs):
        form = InviteUserForm(request.POST)
        
        if form.is_valid():
            email = form.cleaned_data["email"]
            
            # Delete any existing invitation for this email
            UserInvitation.objects.filter(email=email).delete()

            # Create new invitation
            invitation = UserInvitation(email=email, invited_by=request.user)
            invitation.save()

            # Send invitation email
            invitation.send_invitation_email()

            # Return success message for HTMX swap
            return HttpResponse(
                '<div class="p-4 text-center">'
                '<div class="text-green-600 mb-2">'
                '<svg class="w-12 h-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">'
                '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>'
                '</svg>'
                '</div>'
                f'<p class="text-gray-800 font-medium">Invitation sent to {email}!</p>'
                '<p class="text-gray-500 text-sm mt-1">The user will receive an email with instructions to join.</p>'
                '</div>'
            )
        else:
            # Return form with errors
            error_html = '<div class="mb-4">'
            error_html += '<label for="invite-email" class="block text-sm font-medium mb-2 dark:text-white">Email</label>'
            error_html += '<input type="email" id="invite-email" name="email" '
            error_html += 'class="py-3 px-4 block w-full border-red-500 rounded-lg text-sm focus:border-primary focus:ring-primary" '
            error_html += f'value="{form.data.get("email", "")}" required>'
            for error in form.errors.get("email", []):
                error_html += f'<p class="text-red-500 text-sm mt-1">{error}</p>'
            error_html += '</div>'
            return HttpResponse(error_html)