package com.maizehealth.assistant.navigation

import androidx.compose.animation.AnimatedContentTransitionScope
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import com.maizehealth.assistant.presentation.assistant.AiAssistantScreen
import com.maizehealth.assistant.presentation.auth.EmailVerificationScreen
import com.maizehealth.assistant.presentation.auth.ForgotPasswordScreen
import com.maizehealth.assistant.presentation.auth.LoginScreen
import com.maizehealth.assistant.presentation.auth.ProfileSetupScreen
import com.maizehealth.assistant.presentation.auth.RegisterScreen
import com.maizehealth.assistant.presentation.auth.SplashScreen
import com.maizehealth.assistant.presentation.auth.WelcomeScreen
import com.maizehealth.assistant.presentation.farm.FarmManagementScreen
import com.maizehealth.assistant.presentation.history.ScanHistoryScreen
import com.maizehealth.assistant.presentation.home.HomeScreen
import com.maizehealth.assistant.presentation.insights.InsightsScreen
import com.maizehealth.assistant.presentation.profile.ProfileScreen
import com.maizehealth.assistant.presentation.scan.ScanResultScreen
import com.maizehealth.assistant.presentation.scan.ScanScreen
import com.maizehealth.assistant.ui.components.BottomNavItem
import com.maizehealth.assistant.ui.components.MaizeBottomBar

private val mainRoutes = setOf(
    Routes.HOME, Routes.SCAN, Routes.HISTORY, Routes.INSIGHTS, Routes.PROFILE
)

@Composable
fun MaizeNavGraph() {
    val navController = rememberNavController()
    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route ?: Routes.SPLASH
    val showBottomBar = currentRoute in mainRoutes

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                MaizeBottomBar(
                    currentRoute = currentRoute,
                    onNavigate = { route ->
                        navController.navigate(route) {
                            popUpTo(navController.graph.findStartDestination().id) {
                                saveState = true
                            }
                            launchSingleTop = true
                            restoreState = true
                        }
                    }
                )
            }
        }
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = Routes.SPLASH,
            modifier = Modifier.padding(padding),
            enterTransition = { fadeIn(tween(300)) + slideIntoContainer(AnimatedContentTransitionScope.SlideDirection.Start, tween(300)) },
            exitTransition = { fadeOut(tween(200)) + slideOutOfContainer(AnimatedContentTransitionScope.SlideDirection.Start, tween(200)) }
        ) {
            composable(Routes.SPLASH) {
                SplashScreen(onFinished = {
                    navController.navigate(Routes.WELCOME) { popUpTo(Routes.SPLASH) { inclusive = true } }
                })
            }
            composable(Routes.WELCOME) {
                WelcomeScreen(
                    onLogin = { navController.navigate(Routes.LOGIN) },
                    onRegister = { navController.navigate(Routes.REGISTER) }
                )
            }
            composable(Routes.LOGIN) {
                LoginScreen(
                    onLoginSuccess = {
                        navController.navigate(Routes.MAIN) { popUpTo(0) { inclusive = true } }
                    },
                    onRegister = { navController.navigate(Routes.REGISTER) },
                    onForgotPassword = { navController.navigate(Routes.FORGOT_PASSWORD) },
                    onBack = { navController.popBackStack() }
                )
            }
            composable(Routes.REGISTER) {
                RegisterScreen(
                    onRegisterSuccess = { navController.navigate(Routes.EMAIL_VERIFICATION) },
                    onLogin = { navController.popBackStack() },
                    onBack = { navController.popBackStack() }
                )
            }
            composable(Routes.FORGOT_PASSWORD) {
                ForgotPasswordScreen(onBack = { navController.popBackStack() })
            }
            composable(Routes.EMAIL_VERIFICATION) {
                EmailVerificationScreen(
                    onVerified = { navController.navigate(Routes.PROFILE_SETUP) },
                    onBack = { navController.popBackStack() }
                )
            }
            composable(Routes.PROFILE_SETUP) {
                ProfileSetupScreen(
                    onComplete = {
                        navController.navigate(Routes.MAIN) { popUpTo(0) { inclusive = true } }
                    }
                )
            }
            composable(Routes.MAIN) {
                navController.navigate(Routes.HOME) {
                    popUpTo(Routes.MAIN) { inclusive = true }
                }
            }
            composable(Routes.HOME) {
                HomeScreen(
                    onScan = { navController.navigate(Routes.SCAN) },
                    onAiAssistant = { navController.navigate(Routes.AI_ASSISTANT) },
                    onFields = { navController.navigate(Routes.FARM) },
                    onHistory = { navController.navigate(BottomNavItem.HISTORY.route) }
                )
            }
            composable(Routes.SCAN) {
                ScanScreen(
                    onScanComplete = { navController.navigate(Routes.SCAN_RESULT) },
                    onBack = { navController.popBackStack() }
                )
            }
            composable(Routes.SCAN_RESULT) {
                ScanResultScreen(
                    onAskAi = { navController.navigate(Routes.AI_ASSISTANT) },
                    onViewHistory = { navController.navigate(Routes.HISTORY) },
                    onBack = { navController.popBackStack() }
                )
            }
            composable(Routes.AI_ASSISTANT) {
                AiAssistantScreen(onBack = { navController.popBackStack() })
            }
            composable(Routes.HISTORY) {
                ScanHistoryScreen(
                    onItemClick = { navController.navigate(Routes.SCAN_RESULT) }
                )
            }
            composable(Routes.FARM) {
                FarmManagementScreen(onBack = { navController.popBackStack() })
            }
            composable(Routes.INSIGHTS) {
                InsightsScreen()
            }
            composable(Routes.PROFILE) {
                ProfileScreen(
                    onLogout = {
                        navController.navigate(Routes.WELCOME) { popUpTo(0) { inclusive = true } }
                    }
                )
            }
        }
    }
}
