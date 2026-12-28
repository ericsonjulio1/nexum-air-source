import { call, useColorScheme } from 'frappe-ui'
import {
	HelpCircle,
	LayoutGrid,
	LogOut,
	MessageCircle,
	Moon,
	Sun,
	ToggleRight,
} from 'lucide-vue-next'
import { computed, h, ref } from 'vue'
import { showErrorToast } from '../helpers'
import { confirmDialog } from '../helpers/confirm_dialog'
import session from '../session'
import FrappeCloudIcon from './Icons/FrappeCloudIcon.vue'
import { __ } from '../translation'

declare global {
	interface Window {
		is_fc_site?: boolean
	}
}

// whether the site runs on Frappe Cloud, which adds its login and trial banner
export const isFCSite = Boolean(window.is_fc_site)

// The user menu, for the sidebar's dropdown and the phone's You sheet. The
// Frappe Cloud dialog is one: the sidebar renders it, and both open it.
export const showLoginToFCDialog = ref(false)

// Nexum Air: the suite Apps menu (one ERP entry, then the other apps) replaces Switch to Desk, and
// the suite Appearance choice (my_branding suite-theme.js, saved for Desk too) replaces the local
// light/dark toggle wherever the suite theme is loaded. The app list is read once for both menus.
const launcherApp = {name: 'erpnext', title: 'ERP', route: '/desk', logo: '/assets/my_branding/images/icons/erp_app.svg'}
const appMenuItem = (app: any) => ({
	label: app.title,
	icon: h('img', {src: app.logo, class: 'h-5 w-5 rounded'}),
	onClick: () => window.location.assign(app.route),
})
const suiteApps = ref<any[]>([launcherApp])
let suiteAppsRequested = false
function loadSuiteApps() {
	if (suiteAppsRequested) return
	suiteAppsRequested = true
	call('frappe.apps.get_apps').then((apps: any[]) => {
		const siblings = apps.filter(app => app.name !== 'insights')
		if (!siblings.some(app => app.name === 'erpnext')) siblings.unshift(launcherApp)
		suiteApps.value = siblings
	}).catch(() => {}) // the launcher remains reachable if the app list is unavailable
}

export function useUserMenuOptions() {
	const { colorScheme, toggleColorScheme } = useColorScheme()
	const isDark = computed(() => colorScheme.value === 'dark')
	loadSuiteApps()
	const suiteTheme = (window as any).NexumTheme
	const setSuiteTheme = async (choice: string) => {
		await suiteTheme.setChoice(choice)
		window.location.reload()
	}

	const userDropdownOptions = computed(() => {
		// Nexum Air: the phone's You sheet lists these flat and only calls onClick (frappe-ui's Dropdown
		// opens a submenu row and never calls it), so Apps opens the suite launcher and Appearance flips
		// light/dark there.
		const options: any[] = [
			{
				label: __('Apps'),
				icon: h(LayoutGrid),
				submenu: suiteApps.value.map(appMenuItem),
				onClick: () => window.location.assign(launcherApp.route),
			},
			...(suiteTheme ? [{
				label: __('Appearance'),
				icon: h(ToggleRight),
				submenu: ['Light', 'Dark', 'Automatic'].map(label => ({
					label: __(label),
					onClick: () => setSuiteTheme(label.toLowerCase()),
				})),
				onClick: () => setSuiteTheme(isDark.value ? 'light' : 'dark'),
			}] : []),
			{
				label: __('Documentation'),
				icon: h(HelpCircle),
				onClick: () => window.open('https://docs.frappe.io/insights', '_blank'),
			},
			{
				label: __('Join Telegram Group'),
				icon: h(MessageCircle),
				onClick: () => window.open('https://t.me/frappeinsights', '_blank'),
			},
		]

		if (isFCSite) {
			options.push({
				icon: h(FrappeCloudIcon),
				label: __('Login to Frappe Cloud'),
				onClick: () => (showLoginToFCDialog.value = true),
			})
		}

		if (!suiteTheme) {
			options.push({
				label: isDark.value ? __('Light mode') : __('Dark mode'),
				icon: h(isDark.value ? Sun : Moon),
				onClick: toggleColorScheme,
			})
		}
		options.push({
			label: __('Log out'),
			icon: h(LogOut),
			onClick: () =>
				confirmDialog({
					title: __('Log out'),
					message: __('Are you sure you want to log out?'),
					onSuccess: session.logout,
				}),
		})

		return options
	})

	return userDropdownOptions
}

export const loggingInToFC = ref(false)
export function loginToFC() {
	loggingInToFC.value = true
	call('frappe.integrations.frappe_providers.frappecloud_billing.current_site_info')
		.then((data: any) => {
			if (!data.base_url || !data.site_name) {
				throw new Error('Invalid response')
			}
			window.open(`${data.base_url}/dashboard/sites/${data.site_name}`, '_blank')
		})
		.catch(showErrorToast)
		.finally(() => {
			loggingInToFC.value = false
		})
}
