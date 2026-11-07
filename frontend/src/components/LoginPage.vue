<template>
    <div class="login-container">
        <div class="login-card">
            <h1> Examination MAanagement Portal</h1>
            <p>Welcome back! please login to your account.</p>
            <form>
                <div class="form-group">
                    <label for="eamil">Email Address</label>
                    <input type="email" id="email" placeholder="Enter your email"/>
                </div>
                <div class="form-group">
                    <label for="password">Password</label>
                    <input type="password" id="Password" placeholder="Enter your password"/>
                </div>
                <button type="submit">
                    Login
                </button>
            </form>

            <p>
                Don't have an account?
                <a href="/register">Register here</a>
            </p>
        </div>
    </div>
</template>