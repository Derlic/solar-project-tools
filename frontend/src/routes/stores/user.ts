import { writable } from 'svelte/store';

export interface User {
	uid: string;
	username: string;
	token: string;
	name?: string;
	email: string;
	groups?: [string];
	entitlements?: [string];
}

export const user = writable<User | null>(null);
