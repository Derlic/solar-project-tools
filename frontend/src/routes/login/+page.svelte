<script lang='ts'>
    import { Input } from "$lib/components/ui/input"
    import { Label } from "$lib/components/ui/label"
    import { Button } from "$lib/components/ui/button"
    import { Card, CardContent, CardHeader, CardTitle } from "$lib/components/ui/card"

    // src/lib/auth/authentik.ts

    const AUTHENTIK_CLIENT_ID = import.meta.env.VITE_AUTHENTIK_CLIENT_ID;
    const REDIRECT_URI = import.meta.env.VITE_AUTHENTIK_REDIRECT_URI;
    const AUTHENTIK_DOMAIN = import.meta.env.VITE_AUTHENTIK_DOMAIN;

    const SCOPES = ["openid", "profile", "email", "entitlements"]; // adjust as needed

    export function getAuthorizationUrl(): string {
        const oauthParams = {
            response_type: "code",
            client_id: AUTHENTIK_CLIENT_ID,
            redirect_uri: REDIRECT_URI,
            scope: SCOPES.join(" ")
        };

        const queryString = Object.entries(oauthParams)
            .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(value)}`)
            .join("&");

        return `https://${AUTHENTIK_DOMAIN}/application/o/authorize/?${queryString}`;
    }

</script>

<div class="flex ml-50">
    <Card class="w-full mt-75 max-w-md">
        <CardHeader class="flex flex-col items-center">
            <CardTitle class="text-2xl">Welcome!</CardTitle>
            <h2 class="text-lg">Login To Get Started!</h2>
        </CardHeader>
        <CardContent>
            <Button type="submit" class="w-full">
                Login With Authentik
            </Button>
        </CardContent>
    </Card>
</div>

