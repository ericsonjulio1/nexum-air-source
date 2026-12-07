<template>
	<div>
		<Dropdown :options="userDropdownOptions">
			<template v-slot="{ open }">
				<button
					class="flex h-12 items-center rounded-5 py-2 duration-300 ease-in-out"
					:class="
						props.isCollapsed
							? 'w-auto px-0'
							: open
							  ? 'w-52 bg-surface-elevation-2 px-2 shadow-sm'
							  : 'w-52 px-2 hover:bg-surface-gray-3'
					"
				>
					<!-- Nexum Air: the branded Insights icon (vite inlines the stock logo as a data: URI, so spa-brand.css cannot swap it;
					     spa-brand.css still swaps this file to insights_app-dark.svg under [data-theme=dark]). A bound string: a static
					     absolute src would become a module import of a file outside this app and fail the build. -->
					<img
						:src="'/assets/my_branding/images/icons/insights_app.svg?v=c2'"
						alt="logo"
						class="h-8 w-8 flex-shrink-0 rounded-4"
					/>
					<div
						class="flex flex-1 flex-col text-left duration-300 ease-in-out"
						:class="
							props.isCollapsed
								? 'ml-0 w-0 overflow-hidden opacity-0'
								: 'ml-2 w-auto opacity-100'
						"
					>
						<div class="text-base-medium leading-none text-ink-gray-8">Insights</div>
						<div class="mt-1 text-sm leading-none text-ink-gray-6">
							{{
								session.user.full_name == 'Administrator'
									? __(session.user.full_name)
									: session.user.full_name
							}}
						</div>
					</div>
					<div
						class="duration-300 ease-in-out"
						:class="
							props.isCollapsed
								? 'ml-0 w-0 overflow-hidden opacity-0'
								: 'ml-2 w-auto opacity-100'
						"
					>
						<ChevronDown class="h-4 w-4 text-ink-gray-5" aria-hidden="true" />
					</div>
				</button>
			</template>
		</Dropdown>

		<Dialog
			v-model:open="showLoginToFCDialog"
			:title="__('Login to Frappe Cloud?')"
			:message="__('Are you sure you want to login to your Frappe Cloud dashboard?')"
			:actions="[
				{
					label: __('Confirm'),
					variant: 'solid',
					loading: loggingInToFC,
					onClick() {
						loginToFC()

						showLoginToFCDialog.value = false
					},
				},
			]"
		/>
	</div>
</template>

<script setup lang="ts">
import { call, Dropdown, useColorScheme } from 'frappe-ui'
import {
	ChevronDown,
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

const props = defineProps<{ isCollapsed?: boolean }>()

const showLoginToFCDialog = ref(false)

const { colorScheme, toggleColorScheme } = useColorScheme()
const isDark = computed(() => colorScheme.value === 'dark')

// Nexum Air: the suite Apps menu (one ERP entry, then the other apps) replaces Switch to Desk, and
// the suite Appearance choice (my_branding suite-theme.js, saved for Desk too) replaces the local
// light/dark toggle wherever the suite theme is loaded.
const launcherApp = {name: 'erpnext', title: 'ERP', route: '/desk', logo: '/assets/my_branding/images/icons/erp_app.svg'}
const appMenuItem = (app: any) => ({
	label: app.title,
	icon: h('img', {src: app.logo, class: 'h-5 w-5 rounded'}),
	onClick: () => window.location.assign(app.route),
})
const suiteApps = ref<any[]>([launcherApp])
call('frappe.apps.get_apps').then((apps: any[]) => {
	const siblings = apps.filter(app => app.name !== 'insights')
	if (!siblings.some(app => app.name === 'erpnext')) siblings.unshift(launcherApp)
	suiteApps.value = siblings
}).catch(() => {}) // the launcher remains reachable if the app list is unavailable
const suiteTheme = (window as any).NexumTheme

const userDropdownOptions = computed(() => {
	const options: any[] = [
		{label: __('Apps'), icon: h(LayoutGrid), submenu: suiteApps.value.map(appMenuItem)},
		...(suiteTheme ? [{label: __('Appearance'), icon: h(ToggleRight), submenu: ['Light', 'Dark', 'Automatic'].map(label => ({
			label: __(label), onClick: async () => {
				await suiteTheme.setChoice(label.toLowerCase())
				window.location.reload()
			},
		}))}] : []),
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

	if (window.is_fc_site) {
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

const loggingInToFC = ref(false)
function loginToFC() {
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
</script>
