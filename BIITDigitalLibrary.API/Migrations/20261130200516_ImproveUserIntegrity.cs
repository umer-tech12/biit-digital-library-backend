
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    /// <inheritdoc />
    public partial class ImproveUserIntegrity : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddCheckConstraint(
                name: "CK_Users_Email_NotEmpty",
                table: "Users",
                sql: "LEN(LTRIM(RTRIM([Email]))) > 0");

            migrationBuilder.AddCheckConstraint(
                name: "CK_Users_FullName_NotEmpty",
                table: "Users",
                sql: "LEN(LTRIM(RTRIM([FullName]))) > 0");

            migrationBuilder.AddCheckConstraint(
                name: "CK_Users_PasswordHash_NotEmpty",
                table: "Users",
                sql: "LEN(LTRIM(RTRIM([PasswordHash]))) > 0");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropCheckConstraint(
                name: "CK_Users_Email_NotEmpty",
                table: "Users");

            migrationBuilder.DropCheckConstraint(
                name: "CK_Users_FullName_NotEmpty",
                table: "Users");

            migrationBuilder.DropCheckConstraint(
                name: "CK_Users_PasswordHash_NotEmpty",
                table: "Users");
        }
    }
}
