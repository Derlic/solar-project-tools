import type { RequestHandler } from '@sveltejs/kit';

export const GET: RequestHandler = async ({ url }) => {
	// Get individual query parameters
	const code = url.searchParams.get('code');

	return new Response(JSON.stringify({ code }), {
		headers: { 'Content-Type': 'application/json' }
	});
};
